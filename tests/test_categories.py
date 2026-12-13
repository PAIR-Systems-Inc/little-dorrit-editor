"""Regression tests for reference-only alternative category grading."""

from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from little_dorrit_editor.evaluate import LLMJudge, score_matches
from little_dorrit_editor.types import EditAnnotation, ReferenceAnnotation
from scripts.replay_categories import replay_page


def page(**overrides):
    edit = {
        "line_number": 4,
        "original_text": "Here",
        "corrected_text": "Here,",
        "type": "punctuation",
        **overrides,
    }
    return {"image": "test.png", "page_number": 1, "edits": [edit]}


def reference():
    return ReferenceAnnotation.model_validate(
        page(acceptable_types=["punctuation", "insertion"])
    )


def test_allowed_category_preserves_submission_and_penalty():
    pred = EditAnnotation.model_validate(page(type="insertion", line_number=5))
    judge = Mock(return_value={"is_correct": True})
    (match,) = score_matches(reference(), pred, judge)
    judge.assert_called_once()
    assert match.type == "insertion"
    assert (match.tp, match.fp, match.fn) == pytest.approx((0.9, 0.05, 0.05))
    gt, submitted = judge.call_args.args
    prompt = LLMJudge.__new__(LLMJudge)._create_prompt(gt, submitted)
    assert "acceptable_types" not in prompt
    assert '"insertion"' not in prompt
    assert submitted["type"] == "insertion"


def test_direct_judge_cannot_bypass_category_check():
    judge = LLMJudge.__new__(LLMJudge)
    result = judge.evaluate_edit(page()["edits"][0], page(type="deletion")["edits"][0])
    assert result["is_correct"] is False


def test_allowed_type_cannot_rescue_bad_content():
    pred = EditAnnotation.model_validate(page(type="insertion", corrected_text="Here!"))
    judge = Mock(return_value={"is_correct": False})
    fp, fn = score_matches(reference(), pred, judge)
    judge.assert_called_once()
    assert fp.fp == fn.fn == 1


@pytest.mark.parametrize("kind", ["deletion", "unknown", "replacement"])
def test_predicted_allowlist_cannot_authorize_an_edit(kind):
    pred = EditAnnotation.model_validate(page(type=kind, acceptable_types=[kind]))
    judge = Mock()
    fp, fn = score_matches(reference(), pred, judge)
    judge.assert_not_called()
    assert fp.fp == fn.fn == 1


@pytest.mark.parametrize(
    "labels", [[], ["insertion"], ["punctuation", "typo"], ["punctuation"] * 2]
)
def test_reject_invalid_reference(labels):
    with pytest.raises(ValidationError):
        ReferenceAnnotation.model_validate(page(acceptable_types=labels))


def test_legacy_reference_is_strict_and_replay_verifies_baseline():
    strict = ReferenceAnnotation.model_validate(page())
    pred = EditAnnotation.model_validate(page(type="insertion"))
    judge = Mock()
    baseline = score_matches(strict, pred, judge)
    judge.assert_not_called()
    archived = [m.model_dump(mode="json") for m in baseline]
    reviews = {("001-01", "Here", "Here,"): {"is_correct": True, "reasoning": "Exact"}}
    log = []
    updated = replay_page("001", reference(), pred, archived, reviews, log)
    assert updated[0]["tp"] == 1
    assert len(updated) == len(log) == 1
    with pytest.raises(ValueError, match="reproduce"):
        replay_page("001", reference(), pred, archived[:-1], reviews, log)


def test_replay_keeps_existing_judgment():
    pred = EditAnnotation.model_validate(page())
    judge = Mock(return_value={"is_correct": True, "reasoning": "Correct comma"})
    baseline = score_matches(reference(), pred, judge)
    archived = [m.model_dump(mode="json") for m in baseline]
    assert replay_page("001", reference(), pred, archived, {}, []) == archived
