"""Only complete, exact group equivalences can bypass the single-edit judge."""

from itertools import permutations
from unittest.mock import Mock

import pytest

from little_dorrit_editor.evaluate import score_matches
from little_dorrit_editor.grouping import find_groups
from little_dorrit_editor.types import EditAnnotation, ReferenceAnnotation


def edit(before, after, kind="punctuation", line=4, **kwargs):
    return dict(
        original_text=before,
        corrected_text=after,
        type=kind,
        line_number=line,
        **kwargs,
    )


def annotations(refs, preds):
    page = dict(image="test.png", page_number=1)
    return ReferenceAnnotation(**page, edits=refs), EditAnnotation(**page, edits=preds)


def grouped(refs, preds):
    judge = Mock(side_effect=AssertionError("Unexpected content judgment"))
    return score_matches(*annotations(refs, preds), judge)


def test_exact_group_in_either_direction_and_any_order():
    whole = edit("red blue green", "red, blue, green.")
    parts = [edit("red", "red,"), edit("blue", "blue,"), edit("green", "green.")]
    for ordered in permutations(parts):
        result = grouped([whole], ordered)
        assert [r.tp for r in result] == [1]
        assert all(p["original_text"] in result[0].judgement for p in parts)
        result = grouped(ordered, [whole])
        assert [r.tp for r in result] == [1, 1, 1]
        assert len({r.observed_edit_num for r in result}) == 1


@pytest.mark.parametrize(
    "second",
    [
        edit("box", "box,"),
        edit("box open", "box, open"),
        edit("post-box", "post-box,"),
        edit("post-box open", "post-box, open"),
    ],
)
def test_split_independent_or_sequential_with_context(second):
    ref = edit("post box", "post-box,")
    first = edit("post box", "post-box")
    (result,) = grouped([ref], [second, first])
    assert result.tp == 1


def test_mixed_spelling_and_word_insertion_in_a_compound_replacement():
    ref = edit("the grey house", "the gray old house", "replacement")
    first = edit("grey", "gray", "replacement")
    for insertion in ("gray house", "grey house", "house"):
        second = edit(insertion, insertion.replace("house", "old house"), "insertion")
        assert grouped([ref], [first, second])[0].tp == 1


def test_overlapping_anchors_and_combined_prediction_with_extra_context():
    refs = [edit("green and", "green, and"), edit("and blue", "and, blue")]
    prediction = edit("red green and blue sky", "red green, and, blue sky")
    assert [e.tp for e in grouped(refs, [prediction])] == [1, 1]
    assert grouped([prediction], refs)[0].tp == 1


def test_split_line_penalty_uses_furthest_observation():
    ref = edit("post box", "post-box,")
    parts = [edit("post box", "post-box"), edit("box", "box,", line=5)]
    (result,) = grouped([ref], parts)
    assert result.line_diff == 1
    assert (result.tp, result.fp, result.fn) == pytest.approx((0.9, 0.05, 0.05))
    assert [m.tp for m in grouped(parts, [ref])] == [1, 0.9]


@pytest.mark.parametrize(
    "other",
    [
        edit("box", "box!"),
        edit("box", "box, extra"),
        edit("box", "box,", "italicize"),
        edit("box", "box,", "unknown"),
        edit("box", "box,", "capitalization"),
        edit("box", "box,", line=None),
        edit("box", "box,", line=8),
        edit("box", "box,", line=6),
        edit("Box", "Box,"),
        edit("", ","),
        edit("post box", "post-box"),
        edit("box", "box"),
        edit("box.", "box,"),
    ],
)
def test_incomplete_or_invalid_parts_get_no_group_credit(other):
    refs = [edit("post box", "post-box,")]
    preds = [edit("post box", "post-box"), other]
    result = score_matches(
        *annotations(refs, preds), Mock(return_value={"is_correct": False})
    )
    assert sum(r.tp for r in result) == 0
    assert sum(r.fn for r in result) == 1


def test_extra_and_duplicate_operations_are_not_absorbed():
    refs = [edit("post box", "post-box,")]
    first = edit("post box", "post-box")
    second = edit("box", "box,")
    extra = edit("sky", "sky!")
    result = grouped(refs, [first, second, second, extra])
    assert [r.tp for r in result] == [1, 0, 0]
    assert [r.original_text for r in result if r.fp] == ["box", "sky"]


def test_an_unrequested_change_inside_a_combined_prediction_blocks_equivalence():
    refs = [edit("green", "green,"), edit("blue", "blue,")]
    pred = edit("green and blue", "green, or blue,")
    result = score_matches(
        *annotations(refs, [pred]), Mock(return_value={"is_correct": False})
    )
    assert sum(r.tp for r in result) == 0
    assert sum(r.fn for r in result) == 2
    assert sum(r.fp for r in result) == 1


def test_repeated_anchors_and_overlapping_groups_cannot_reuse_a_prediction():
    ref = edit("post box", "post-box,")
    first, second = edit("post box", "post-box"), edit("box", "box,")
    result = grouped([ref, ref], [first, second])
    assert [r.tp for r in result] == [1, 0]
    assert result[1].fn == 1
    refs = [edit("blue and blue", "blue, and blue,")]
    preds = [edit("blue", "blue,")] * 2
    gt, pred = annotations(refs, preds)
    assert not find_groups(gt.edits, pred.edits)


def test_archived_scoring_explicitly_bypasses_group_matching():
    refs = [edit("post box", "post-box,")]
    preds = [edit("post box", "post-box"), edit("box", "box,")]
    judge = Mock(return_value={"is_correct": False})
    old = score_matches(*annotations(refs, preds), judge, allow_groups=False)
    assert [r.fp for r in old] == [1, 1, 0]
    assert old[-1].fn == 1
    judge.assert_called_once()


def test_word_and_adjacent_punctuation_can_be_separate_changes():
    ref = edit(
        "cat", "dog,", "replacement", acceptable_types=["replacement", "punctuation"]
    )
    parts = [edit("cat", "dog", "replacement"), edit("dog", "dog,")]
    assert grouped([ref], parts)[0].tp == 1


def test_identical_text_on_a_distant_line_cannot_take_a_piece_of_an_exact_group():
    refs = [edit("red in", "red, in", line=1), edit("green red", "green, red,")]
    parts = [edit("red", "red,"), edit("green", "green,")]
    result = grouped(refs, parts)
    assert [e.tp for e in result] == [1, 0]
    assert result[1].fn == 1


def test_complete_single_submission_keeps_the_ordinary_judge():
    ref = edit("post box", "post-box,")
    preds = [ref, edit("post box", "post-box"), edit("box", "box,")]
    judge = Mock(return_value={"is_correct": True})
    matches = score_matches(*annotations([ref], preds), judge)
    judge.assert_called_once()
    assert [m.tp for m in matches] == [1, 0, 0]
    assert sum(m.fp for m in matches) == 2
