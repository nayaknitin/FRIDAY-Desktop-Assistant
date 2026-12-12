
import os
import sys
import sqlite3

from pathlib import Path
from datetime import datetime


def get_data_directory():

    if sys.platform == "win32":

        base = Path(
            os.environ.get("LOCALAPPDATA")
            or Path.home() / "AppData" / "Local"
        )

    elif sys.platform == "darwin":

        base = Path.home() / "Library" / "Application Support"

    else:

        base = Path(
            os.environ.get("XDG_DATA_HOME")
            or Path.home() / ".local" / "share"
        )

    directory = base / "FRIDAY"

    directory.mkdir(parents=True, exist_ok=True)

    return directory


class History:

    def __init__(self, path=None):

        if path is None:
            path = get_data_directory() / "history.sqlite3"

        path = Path(path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.db = sqlite3.connect(path)

        self.db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                role TEXT,
                body TEXT,
                stamp TEXT
            )
        """)

        self.db.commit()

    def add(self, role, body):

        self.db.execute(
            """
            INSERT INTO messages(role, body, stamp)
            VALUES (?, ?, ?)
            """,
            (
                role,
                body,
                datetime.now().isoformat(
                    timespec="seconds"
                )
            )
        )

        self.db.commit()

    def recent(self, limit=200):

        rows = self.db.execute(
            """
            SELECT role, body
            FROM messages
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return list(reversed(rows))

    def clear(self):

        self.db.execute("DELETE FROM messages")
        self.db.commit()

    def close(self):

        self.db.close()
