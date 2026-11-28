import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


DATABASE_PATH = Path(__file__).resolve().parents[2] / "data" / "shortcuts.sqlite3"


@contextmanager
def _connection() -> Iterator[sqlite3.Connection]:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS shortcuts (
                slot INTEGER PRIMARY KEY CHECK (slot BETWEEN 1 AND 4),
                url TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_shortcuts() -> list[dict[str, int | str]]:
    with _connection() as connection:
        rows = connection.execute(
            "SELECT slot, url FROM shortcuts ORDER BY slot"
        ).fetchall()
    return [{"slot": row["slot"], "url": row["url"]} for row in rows]


def save_shortcut(slot: int, url: str) -> None:
    with _connection() as connection:
        connection.execute(
            """
            INSERT INTO shortcuts (slot, url)
            VALUES (?, ?)
            ON CONFLICT(slot) DO UPDATE SET
                url = excluded.url,
                updated_at = CURRENT_TIMESTAMP
            """,
            (slot, url),
        )


def delete_shortcut(slot: int) -> None:
    with _connection() as connection:
        connection.execute("DELETE FROM shortcuts WHERE slot = ?", (slot,))
