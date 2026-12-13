"""Replay Phase 1 offline against the published, content-reviewed baseline."""

import csv
import json

from little_dorrit_editor.content_cache import cached_judge, open_cache
from little_dorrit_editor.evaluate import score_matches
from little_dorrit_editor.grouping import find_groups
from scripts.replay_categories import DATA, load_snapshot, metrics, read_json

REVIEW = DATA / "grouping_review"


def _miss(*_):
    raise ValueError("Uncached content decision. Review this pair before rescoring.")


def _key(row):
    return (
        row["type"],
        row["original_text"],
        row["corrected_text"],
        row["observed_line_number"],
        row["line_diff"],
    )


def _describe(edits, indexes):
    return " | ".join(
        f"L{e.line_number} {e.type} {e.original_text!r} → {e.corrected_text!r}"
        for e in (edits[i] for i in indexes)
    )


def replay_page(db, ref, pred, archived):
    judge = cached_judge(db, ref.image, _miss)
    baseline = score_matches(ref, pred, judge, allow_groups=False)
    saved = {}
    for match, row in zip(baseline, archived, strict=True):
        item = match.model_dump(mode="json")
        if match.tp:
            saved[_key(item)] = item["judgement"] = row["judgement"]
        if item != row:
            raise ValueError(f"Baseline changed for {ref.image}")
    groups = find_groups(ref.edits, pred.edits)
    if not groups:
        return archived, []

    revised = []
    grouped_count = sum(len(group.references) for group in groups)
    for match in score_matches(ref, pred, judge):
        row = match.model_dump(mode="json")
        if row["tp"] and len(revised) >= grouped_count:
            row["judgement"] = saved.get(_key(row), row["judgement"])
        revised.append(row)
    if sum(e["expected_edit_num"] is not None for e in revised) != len(ref.edits):
        raise ValueError("Grouping changed the reference count")
    return revised, [
        {
            "direction": "split" if len(g.predictions) > 1 else "combined",
            "reference": _describe(ref.edits, g.references),
            "prediction": _describe(pred.edits, g.predictions),
        }
        for g in groups
    ]


def write_csv(filename, rows):
    with (REVIEW / filename).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    REVIEW.mkdir(exist_ok=True)
    models = read_json(REVIEW / "baseline_results.json")
    refs, predictions = load_snapshot(models)
    rows, changes = [], []
    with open_cache(DATA / "content.sqlite3") as db:
        for model in models:
            mid = model["model_id"]
            before, after = [], []
            start = len(changes)
            for run in model["file_results"]:
                page, date = run["file_id"], run["annotation_date"]
                before.extend(run["details"])
                run["details"], groups = replay_page(
                    db, refs[page], predictions[mid, page, date], run["details"]
                )
                after.extend(run["details"])
                changes.extend(
                    dict(model_id=mid, page=page, annotation_date=date, **group)
                    for group in groups
                )
            old, new = metrics(before), metrics(after)
            rows.append(
                {
                    "model": model["model_name"],
                    "model_id": mid,
                    "published_f1": old["f1"],
                    "revised_f1": new["f1"],
                    "delta": new["f1"] - old["f1"],
                    "groups": len(changes) - start,
                    "published_precision": old["precision"],
                    "revised_precision": new["precision"],
                    "published_recall": old["recall"],
                    "revised_recall": new["recall"],
                }
            )

    rows.sort(key=lambda r: -r["revised_f1"])
    write_csv("comparison.csv", rows)
    write_csv("changes.csv", changes)
    (REVIEW / "revised_results.json").write_text(json.dumps(models, indent=2))
    print(f"Verified {len(predictions)} runs. Found {len(changes)} exact groups.")


if __name__ == "__main__":
    main()
