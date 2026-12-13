"""Replay a frozen private category review against the published page runs.

Run from the repository root with python -m scripts.replay_categories.
This uses no API. Each strict replay must reproduce every archived detail
before the revised scores are written to the private review directory.
"""

import csv
import json
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from little_dorrit_editor.evaluate import load_prediction, score_matches
from little_dorrit_editor.types import EditAnnotation, ReferenceAnnotation

DATA = Path("data/eval")
REVIEW = DATA / "category_review"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def text_pair(edit):
    return edit["original_text"], edit["corrected_text"]


def reference_key(edit):
    return edit["line_number"], *text_pair(edit)


def metrics(details):
    tp, fp, fn = (sum(d[key] for d in details) for key in ("tp", "fp", "fn"))
    return {
        "precision": tp / (tp + fp) if tp + fp else 0,
        "recall": tp / (tp + fn) if tp + fn else 0,
        "f1": 2 * tp / (2 * tp + fp + fn) if tp else 0,
    }


def recover_judgments(page, reference, prediction, archived):
    # Historical matching was greedy. Reconstruct its decisions in order.
    # The archived edit indices are positions after grouping, not input indices.
    hits = deque(d for d in archived if d["tp"])
    saved = {}

    def historical(gt, pred):
        key = reference_key(gt)
        if key in saved:
            raise ValueError(f"Ambiguous reference on {page}")
        hit = hits[0] if hits else None
        if (
            hit
            and hit["type"] == pred["type"]
            and text_pair(hit) == text_pair(pred)
            and hit["observed_line_number"] == pred["line_number"]
            and hit["line_diff"] == abs(gt["line_number"] - pred["line_number"])
        ):
            saved[key] = {"is_correct": True, "reasoning": hits.popleft()["judgement"]}
        else:
            saved[key] = {"is_correct": False}
        return saved[key]

    baseline = score_matches(reference, prediction, historical, allow_groups=False)
    if hits or [d.model_dump(mode="json") for d in baseline] != archived:
        raise ValueError(f"Cannot reproduce archived matches on {page}")

    return saved


def replay_page(page, reference, prediction, archived, reviews, log):
    ids = {
        reference_key(edit.model_dump()): f"{page}-{i:02}"
        for i, edit in enumerate(reference.edits, 1)
    }
    if len(ids) != len(reference.edits):
        raise ValueError(f"Ambiguous reference on {page}")
    strict = EditAnnotation.model_validate(reference.model_dump())
    saved = recover_judgments(page, strict, prediction, archived)

    def reviewed(gt, pred):
        key = reference_key(gt)
        if gt["type"] == pred["type"]:
            return saved[key]
        decision = reviews[ids[key], *text_pair(pred)]
        log.append(
            (ids[key], pred["type"], decision["is_correct"], decision["reasoning"])
        )
        return decision

    return [
        d.model_dump(mode="json")
        for d in score_matches(reference, prediction, reviewed, allow_groups=False)
    ]


def load_snapshot(models):
    rubric = read_json(REVIEW / "rubric.json")
    paths = read_json(REVIEW / "runs.json")
    runs = {(model, page, date): Path(path) for model, page, date, path in paths}
    published = [
        (m["model_id"], f["file_id"], f["annotation_date"])
        for m in models
        for f in m["file_results"]
    ]
    if len(paths) != len(runs) or Counter(published) != Counter(runs.keys()):
        raise ValueError("Published runs differ from the frozen snapshot")

    references = {}
    for page in {key[1] for key in runs}:
        ref = ReferenceAnnotation.model_validate(read_json(DATA / f"{page}.json"))
        references[page] = ref
        for i, edit in enumerate(ref.edits, 1):
            row = rubric[f"{page}-{i:02}"]
            if edit.model_dump(exclude_none=True) != {
                k: row[k] for k in edit.model_dump(exclude_none=True)
            }:
                raise ValueError(f"Reference {page}-{i:02} differs from review")

    def load_run(key):
        pred = load_prediction(runs[key], references[key[1]])
        if pred.annotation_date != key[2]:
            raise ValueError(f"Wrong prediction for {key}")
        return pred

    with ThreadPoolExecutor(max_workers=12) as executor:
        predictions = dict(
            zip(published, executor.map(load_run, published), strict=True)
        )

    return references, predictions


def main():
    models = read_json(REVIEW / "baseline_results.json")
    decisions = read_json(REVIEW / "content.json")
    reviews = {(d["reference"], *text_pair(d)): d for d in decisions}
    if len(reviews) != len(decisions) or any(
        type(d["is_correct"]) is not bool for d in decisions
    ):
        raise ValueError("Duplicate or invalid content review")
    references, predictions = load_snapshot(models)
    rows, ledger = [], []
    for model in models:
        mid = model["model_id"]
        before, after, log = [], [], []
        for run in model["file_results"]:
            page = run["file_id"]
            key = (mid, page, run["annotation_date"])
            before.extend(run["details"])
            start = len(log)
            run["details"] = replay_page(
                page, references[page], predictions[key], run["details"], reviews, log
            )
            ledger.extend((mid, key[2], *entry) for entry in log[start:])
            after.extend(run["details"])
        old, new = metrics(before), metrics(after)
        rows.append(
            {
                "model": model["model_name"],
                "model_id": mid,
                "runs": len(model["file_results"]),
                "published_f1": old["f1"],
                "revised_f1": new["f1"],
                "delta": new["f1"] - old["f1"],
                "additional_matches": sum(entry[2] for entry in log),
                "newly_eligible": len(log),
                "published_precision": old["precision"],
                "revised_precision": new["precision"],
                "published_recall": old["recall"],
                "revised_recall": new["recall"],
            }
        )

    rows.sort(key=lambda r: -r["revised_f1"])
    with (REVIEW / "comparison.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with (REVIEW / "ledger.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["model_id", "annotation_date", "reference", "type", "credited", "reason"]
        )
        writer.writerows(ledger)
    (REVIEW / "revised_results.json").write_text(json.dumps(models, ensure_ascii=False))


if __name__ == "__main__":
    main()
