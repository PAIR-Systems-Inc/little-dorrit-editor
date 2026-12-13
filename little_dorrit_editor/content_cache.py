"""Private, persistent content judgments shared by benchmark workers."""

import hashlib
import json
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

Edit = dict[str, Any]
Judge = Callable[[Edit, Edit], dict[str, Any]]


def content_key(image: str, gt: Edit, pred: Edit) -> str:
    """Identify the reference and submitted texts after the category gate."""
    fields = (
        "content-v1",
        image,
        gt["line_number"],
        gt["type"],
        gt["original_text"],
        gt["corrected_text"],
        pred["original_text"],
        pred["corrected_text"],
    )
    return hashlib.sha256(json.dumps(fields, ensure_ascii=True).encode()).hexdigest()


@contextmanager
def open_cache(path: Path) -> Iterator[sqlite3.Connection]:
    db = sqlite3.connect(path, timeout=60)
    try:
        db.execute(
            "CREATE TABLE IF NOT EXISTS judgments ("
            "key TEXT PRIMARY KEY, correct INTEGER NOT NULL CHECK(correct IN (0,1)), "
            "reason TEXT NOT NULL)"
        )
        yield db
    finally:
        db.close()


def cached_judge(db: sqlite3.Connection, image: str, judge: Judge) -> Judge:
    def evaluate(gt: Edit, pred: Edit) -> dict[str, Any]:
        key = content_key(image, gt, pred)
        query = "SELECT correct, reason FROM judgments WHERE key=?"
        row = db.execute(query, (key,)).fetchone()
        if row is None:
            # Don't hold a database lock during network I/O. Concurrent misses
            # must all use the first committed decision, even if the LLM varies.
            result = judge(gt, pred)
            if type(result.get("is_correct")) is not bool:
                raise ValueError("Expected a boolean is_correct from the content judge")
            reason = result.get("reasoning", "")
            if not isinstance(reason, str):
                raise ValueError("Invalid content judgment reasoning")
            with db:
                db.execute(
                    "INSERT INTO judgments VALUES (?, ?, ?) ON CONFLICT(key) DO NOTHING",
                    (key, result["is_correct"], reason),
                )
                row = db.execute(query, (key,)).fetchone()
        return {"is_correct": bool(row[0]), "reasoning": row[1]}

    return evaluate
