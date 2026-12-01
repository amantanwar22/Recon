import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from dataclasses import asdict
from datetime import date, datetime, timezone
from pathlib import Path

from recon.harness import PROJECT_ROOT, ReleaseReview


@contextmanager
def open_history() -> Iterator[sqlite3.Connection]:
    default_path = PROJECT_ROOT / ".recon" / "checks.sqlite3"
    db_path = Path(os.environ.get("RECON_DB_PATH", default_path))
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS release_checks (
                id INTEGER PRIMARY KEY,
                checked_at TEXT NOT NULL,
                payload TEXT NOT NULL
            )
        """)
        yield connection


def save_check(
    question: str,
    release_date: date,
    on_call_signoff_recorded: bool,
    review: ReleaseReview,
) -> None:
    payload = {
        "question": question,
        "release_date": release_date.isoformat(),
        "on_call_signoff_recorded": on_call_signoff_recorded,
        "review": asdict(review),
    }
    with open_history() as connection:
        connection.execute(
            "INSERT INTO release_checks (checked_at, payload) VALUES (?, ?)",
            (datetime.now(timezone.utc).isoformat(), json.dumps(payload)),
        )


def list_checks() -> list[dict]:
    with open_history() as connection:
        rows = connection.execute(
            "SELECT id, checked_at, payload FROM release_checks ORDER BY id DESC LIMIT 50"
        ).fetchall()

    return [
        {"id": check_id, "checked_at": checked_at, **json.loads(payload)}
        for check_id, checked_at, payload in rows
    ]
