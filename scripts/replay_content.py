"""Resolve inconsistent archived content verdicts and seed the private cache."""

import csv
import json
from collections import Counter, defaultdict

from little_dorrit_editor.content_cache import content_key, open_cache
from little_dorrit_editor.evaluate import score_matches
from scripts.replay_categories import (
    DATA,
    load_snapshot,
    metrics,
    read_json,
    recover_judgments,
    reference_key,
    text_pair,
)

REVIEW = DATA / "content_review"


def write_rows(name, rows):
    with (REVIEW / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def check_reviews(counts, decisions):
    split = {key for key, votes in counts.items() if len(votes) > 1}
    reviews = {(d["reference"], *text_pair(d)): d for d in decisions}
    if set(reviews) != split or len(reviews) != len(decisions):
        raise ValueError("Review each conflicting text pair exactly once")
    for d in decisions:
        if type(d["is_correct"]) is not bool or not d.get("reasoning"):
            raise ValueError("Every verdict needs a boolean and a reason")
    return reviews


def main():
    models = read_json(REVIEW / "baseline_results.json")
    refs, predictions = load_snapshot(models)
    ids = {}
    targets = {}
    for page, ref in refs.items():
        for i, edit in enumerate(ref.edits, 1):
            key = page, reference_key(edit.model_dump())
            if key in ids:
                raise ValueError(f"Ambiguous reference on {page}")
            ids[key] = f"{page}-{i:02}"
            targets[ids[key]] = edit

    counts = defaultdict(Counter)
    cache = {}
    changes = []
    rows = []
    path = REVIEW / "decisions.json"
    decisions = read_json(path) if path.exists() else []
    reviews = {(d["reference"], *text_pair(d)): d for d in decisions}

    def replay(mid, run):
        page, date = run["file_id"], run["annotation_date"]
        ref, prediction = refs[page], predictions[mid, page, date]
        saved = recover_judgments(page, ref, prediction, run["details"])

        def resolve(gt, pred):
            key = reference_key(gt)
            original = saved[key]
            pair = (ids[page, key], *text_pair(pred))
            counts[pair][original["is_correct"]] += 1
            decision = reviews.get(pair, original)
            correct = decision["is_correct"]
            digest = content_key(ref.image, gt, pred)
            cache[digest] = (
                correct,
                (
                    decision["reasoning"]
                    if pair in reviews
                    else "Reused historical content verdict."
                ),
            )
            if original["is_correct"] == correct:
                return original
            changes.append(
                {
                    "model_id": mid,
                    "annotation_date": date,
                    "reference": pair[0],
                    "original_text": pair[1],
                    "corrected_text": pair[2],
                    "credited": correct,
                    "reasoning": decision["reasoning"],
                }
            )
            return decision

        return [
            d.model_dump(mode="json") for d in score_matches(ref, prediction, resolve, allow_groups=False)
        ]

    for model in models:
        mid = model["model_id"]
        before, after = [], []
        start = len(changes)
        for run in model["file_results"]:
            before.extend(run["details"])
            run["details"] = replay(mid, run)
            after.extend(run["details"])
        old, new = metrics(before), metrics(after)
        gained = sum(c["credited"] for c in changes[start:])
        rows.append(
            {
                "model": model["model_name"],
                "model_id": mid,
                "published_f1": old["f1"],
                "revised_f1": new["f1"],
                "delta": new["f1"] - old["f1"],
                "gained": gained,
                "lost": len(changes) - start - gained,
                "published_precision": old["precision"],
                "revised_precision": new["precision"],
                "published_recall": old["recall"],
                "revised_recall": new["recall"],
            }
        )

    cases = [
        dict(reference=ref, original_text=a, corrected_text=b)
        for (ref, a, b), votes in sorted(counts.items())
        if len(votes) > 1
    ]
    (REVIEW / "cases.json").write_text(json.dumps(cases, indent=2, ensure_ascii=False))
    if not path.exists():
        return
    reviews = check_reviews(counts, decisions)
    if len(cache) != len(counts):
        raise ValueError("Ambiguous content key")
    audit = [
        {
            "line": targets[pair[0]].line_number,
            "reference_original": targets[pair[0]].original_text,
            "reference_corrected": targets[pair[0]].corrected_text,
            **d,
            "prior_accepts": counts[pair][True],
            "prior_rejects": counts[pair][False],
            "changed": counts[pair][not d["is_correct"]],
        }
        for pair, d in reviews.items()
    ]
    rows.sort(key=lambda r: -r["revised_f1"])
    write_rows("comparison.csv", rows)
    write_rows("review.csv", audit)
    write_rows("changes.csv", changes)
    (REVIEW / "revised_results.json").write_text(json.dumps(models, indent=2))
    # All baseline details and all decisions have been checked before any cache write.
    with open_cache(DATA / "content.sqlite3") as db, db:
        db.executemany(
            "INSERT INTO judgments VALUES (?, ?, ?) ON CONFLICT(key) DO UPDATE SET "
            "correct=excluded.correct, reason=excluded.reason",
            [(k, *value) for k, value in cache.items()],
        )
    print(
        f"Reviewed {len(cases)} conflicts. Changed {len(changes)} judgments. Cached {len(cache)} pairs."
    )


if __name__ == "__main__":
    main()
