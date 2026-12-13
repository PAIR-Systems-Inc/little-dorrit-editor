"""Shared content judgments must not bypass category or location scoring."""

import json
from unittest.mock import Mock, patch

import pytest

from little_dorrit_editor.content_cache import cached_judge, content_key, open_cache
from little_dorrit_editor.evaluate import evaluate
from scripts.replay_content import check_reviews

GT = dict(type="punctuation", line_number=4, original_text="yes", corrected_text="yes,")


def test_reference_and_both_texts_identify_a_verdict():
    key = content_key("a.png", GT, GT)
    assert key != content_key("b.png", GT, GT)
    for field in GT:
        assert key != content_key("a.png", {**GT, field: "other"}, GT)
    for field in ("original_text", "corrected_text"):
        assert key != content_key("a.png", GT, {**GT, field: "other"})
    pred = dict(GT, type="insertion", line_number=7, notes="extra", confidence=0.5)
    assert key == content_key("a.png", GT, pred)


def test_first_committed_answer_wins_concurrent_misses(tmp_path):
    path = tmp_path / "cache.db"
    with open_cache(path) as db, open_cache(path) as other:
        winner = {"is_correct": False, "reasoning": "Wrong source"}

        def delayed(gt, pred):
            cached_judge(other, "a", Mock(return_value=winner))(gt, pred)
            return {"is_correct": True}

        assert cached_judge(db, "a", delayed)(GT, GT) == winner
    with open_cache(path) as db:
        assert cached_judge(db, "a", Mock(side_effect=AssertionError))(GT, GT) == winner


def test_malformed_response_is_not_cached(tmp_path):
    judge = Mock(side_effect=[{"is_correct": "false"}, {"is_correct": True}])
    with open_cache(tmp_path / "cache.db") as db:
        check = cached_judge(db, "a", judge)
        with pytest.raises(ValueError, match="boolean"):
            check(GT, GT)
        assert check(GT, GT)["is_correct"]
        assert judge.call_count == 2


def test_private_eval_reuses_content_but_recalculates_line_penalty(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "data" / "eval"
    directory.mkdir(parents=True)
    ref = directory / "001.json"
    pred = tmp_path / "pred.json"
    page = dict(image="001.png", page_number=1)
    labels = ["punctuation", "insertion"]
    ref.write_text(json.dumps(dict(page, edits=[dict(GT, acceptable_types=labels)])))
    with patch("little_dorrit_editor.evaluate.LLMJudge") as judge:
        judge.return_value.evaluate_edit.return_value = {"is_correct": True}
        pred.write_text(json.dumps(dict(page, edits=[GT])))
        assert evaluate(ref, pred, "A").details[0].tp == 1
        for kind, score in (("insertion", 0.6), ("deletion", 0)):
            edit = dict(GT, line_number=6, type=kind)
            pred.write_text(json.dumps(dict(page, edits=[edit])))
            assert evaluate(ref, pred, "B").details[0].tp == pytest.approx(score)
        judge.assert_called_once()
        judge.return_value.evaluate_edit.assert_called_once()


def test_only_disagreements_may_be_overridden():
    counts = {("001-01", "yes", "yes,"): {True: 2, False: 1}}
    review = dict(GT, reference="001-01", is_correct=True, reasoning="Same change")
    assert len(check_reviews(counts, [review])) == 1
    for bad in ([], [review, review], [dict(review, is_correct="true")]):
        with pytest.raises(ValueError):
            check_reviews(counts, bad)
    with pytest.raises(ValueError):
        check_reviews({("001-01", "yes", "yes,"): {True: 2}}, [review])
