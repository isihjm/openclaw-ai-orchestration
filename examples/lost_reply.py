"""Simulate a restart after a lost reply. No network, model or credentials."""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing


def deliver(db, key, message):
    # This toy receiver owns both the unique key and the final message.
    # A real external service needs its own idempotency guarantees.
    with db:
        cursor = db.execute(
            "INSERT INTO messages VALUES (?, ?) ON CONFLICT(request_id) DO NOTHING",
            (key, message),
        )
        if cursor.rowcount == 1:
            return "SENT"
        return lookup(db, key, message)


def lookup(db, key, message):
    row = db.execute(
        "SELECT body FROM messages WHERE request_id = ?", (key,)
    ).fetchone()
    if row is None:
        return "ABSENT"
    return "CONFIRMED" if row[0] == message else "CONFLICT"


def resume(db, key, message, *, readable=True):
    # Lack of access to the receipt is not evidence of a failed write.
    if not readable:
        return "HOLD"
    status = lookup(db, key, message)
    if status == "ABSENT":
        return deliver(db, key, message)
    return status


def main():
    with TemporaryDirectory() as folder:
        path = Path(folder) / "receiver.sqlite"
        with closing(sqlite3.connect(path)) as db:
            db.execute("CREATE TABLE messages(request_id TEXT PRIMARY KEY, body TEXT NOT NULL)")
            deliver(db, "A", "Reminder")  # Commit, then discard the reply.

        # Reopen with no in-memory delivery history. The original ID survives.
        with closing(sqlite3.connect(path)) as db:
            cases = [
                ("Lost reply", "A", "Reminder", True, "CONFIRMED", 1),
                ("Receipt unavailable", "A", "Reminder", False, "HOLD", 1),
                ("ID reused for new text", "A", "Different", True, "CONFLICT", 1),
                ("Independent request", "B", "Reminder", True, "SENT", 2),
            ]
            for label, key, body, readable, expected, total in cases:
                result = resume(db, key, body, readable=readable)
                count = db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
                print(f"{label:24} {result:10} messages={count}")
                if (result, count) != (expected, total):
                    raise RuntimeError(f"Unexpected result for {label}")
            print(f"{len(cases)}/{len(cases)} checks passed.")


if __name__ == "__main__":
    main()
