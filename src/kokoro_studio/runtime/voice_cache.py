"""Store downloaded Kokoro voices separately from projects and the shared Hub cache."""

import sqlite3
from contextlib import closing
from pathlib import Path


class VoiceCache:
    def __init__(self, database: Path):
        self.database = database
        database.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            db.execute('PRAGMA auto_vacuum = FULL')
            db.execute(
                'CREATE TABLE IF NOT EXISTS voices ('
                'code TEXT PRIMARY KEY, revision INTEGER NOT NULL, content BLOB)'
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database, timeout=5)

    def lookup(self, code: str) -> tuple[int | None, bytes | None]:
        with closing(self._connect()) as db:
            row = db.execute(
                'SELECT revision, content FROM voices WHERE code = ?', (code,)
            ).fetchone()
        return (row[0], row[1]) if row is not None else (None, None)

    def save(self, code: str, revision: int | None, content: bytes) -> bool:
        with closing(self._connect()) as db, db:
            if revision is None:
                result = db.execute(
                    'INSERT INTO voices VALUES (?, 1, ?) ON CONFLICT DO NOTHING',
                    (code, content),
                )
            else:
                result = db.execute(
                    'UPDATE voices SET revision = revision + 1, content = ? '
                    'WHERE code = ? AND revision = ?',
                    (content, code, revision),
                )
            return result.rowcount == 1

    def remove(self, code: str) -> None:
        with closing(self._connect()) as db, db:
            # A removed voice must stay removed when the old Hub cache is present.
            db.execute(
                'INSERT INTO voices VALUES (?, 1, NULL) '
                'ON CONFLICT(code) DO UPDATE SET revision = revision + 1, content = NULL',
                (code,),
            )
