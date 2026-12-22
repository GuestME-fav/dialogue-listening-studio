"""Manage local project drafts and their latest successful WAV."""

import json
import shutil
import sqlite3
import uuid
from contextlib import closing
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

from kokoro_studio.core.direction import Direction


class ProjectConflict(RuntimeError):
    """The project was updated or removed in another window."""


@dataclass(frozen=True)
class Draft:
    title: str
    text: str
    speakers: list[list[str]]
    speed: float
    pause: float
    speaker_pitches: list[int]
    balance_speakers: bool = False
    expressive: bool = False
    directions: tuple[Direction, ...] = ()


@dataclass(frozen=True)
class Project:
    id: int
    revision: int
    title: str
    updated: str
    bytes: int


class ProjectStore:
    def __init__(self, database: Path):
        self.database = database
        database.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            # Reclaim deleted audio pages at commit so disk usage can shrink.
            db.execute('PRAGMA auto_vacuum = FULL')
            db.execute(
                'CREATE TABLE IF NOT EXISTS projects ('
                'id INTEGER PRIMARY KEY AUTOINCREMENT, revision INTEGER NOT NULL, '
                'title TEXT NOT NULL, updated TEXT NOT NULL, draft TEXT NOT NULL, '
                'audio BLOB)'
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database, timeout=5)

    def list(self) -> list[Project]:
        with closing(self._connect()) as db:
            rows = db.execute(
                'SELECT id, revision, title, updated, '
                'length(CAST(draft AS BLOB)) + coalesce(length(audio), 0) '
                'FROM projects ORDER BY updated DESC, id DESC'
            )
            return [Project(*row) for row in rows]

    def save(
        self, draft: Draft, current: Project | None = None, wav: Path | None = None
    ) -> Project:
        title = draft.title.strip()
        if not title:
            raise ValueError('Enter a project name.')
        updated = datetime.now(UTC).isoformat(timespec='microseconds')
        settings = asdict(draft)
        if not draft.balance_speakers:
            settings.pop('balance_speakers')
        if not draft.expressive:
            settings.pop('expressive')
        if not draft.directions:
            settings.pop('directions')
        data = json.dumps(settings, ensure_ascii=False)
        with closing(self._connect()) as db, db:
            if current is None:
                row = db.execute(
                    'INSERT INTO projects (revision, title, updated, draft) '
                    'VALUES (1, ?, ?, ?) RETURNING id, revision',
                    (title, updated, data),
                ).fetchone()
            else:
                row = db.execute(
                    'UPDATE projects SET revision = revision + 1, '
                    'title = ?, updated = ?, draft = ? '
                    'WHERE id = ? AND revision = ? RETURNING id, revision',
                    (title, updated, data, current.id, current.revision),
                ).fetchone()
            if row is None:
                raise ProjectConflict(
                    'The project changed. Open it again before saving.'
                )
            project_id, revision = row
            if wav is not None:
                with wav.open('rb') as source:
                    size = wav.stat().st_size
                    db.execute(
                        'UPDATE projects SET audio = zeroblob(?) WHERE id = ?',
                        (size, project_id),
                    )
                    with db.blobopen('projects', 'audio', project_id) as target:
                        shutil.copyfileobj(source, target)
                        if target.tell() != size:
                            raise OSError(
                                'The generated audio changed during the save.'
                            )
            else:
                size = db.execute(
                    'SELECT coalesce(length(audio), 0) FROM projects WHERE id = ?',
                    (project_id,),
                ).fetchone()[0]
            return Project(
                project_id, revision, title, updated, size + len(data.encode('utf-8'))
            )

    def open(
        self, project_id: int, output_dir: Path
    ) -> tuple[Project, Draft, str | None]:
        with closing(self._connect()) as db, db:
            db.execute('BEGIN')
            row = db.execute(
                'SELECT revision, title, updated, draft, length(audio) '
                'FROM projects WHERE id = ?',
                (project_id,),
            ).fetchone()
            if row is None:
                raise ProjectConflict('The project was deleted.')
            revision, title, updated, data, size = row
            settings = json.loads(data)
            if 'directions' in settings:
                settings['directions'] = tuple(
                    Direction(**direction) for direction in settings['directions']
                )
            if 'pitch' in settings:
                legacy_pitch = settings.pop('pitch')
                settings.setdefault(
                    'speaker_pitches', [legacy_pitch] * len(settings['speakers'])
                )
            draft = Draft(**settings)
            project = Project(
                project_id,
                revision,
                title,
                updated,
                (size or 0) + len(data.encode('utf-8')),
            )
            if not size:
                return project, draft, None
            preview = output_dir / f'{uuid.uuid4().hex}.wav'
            try:
                with (
                    db.blobopen(
                        'projects', 'audio', project_id, readonly=True
                    ) as source,
                    preview.open('xb') as target,
                ):
                    shutil.copyfileobj(source, target)
            except BaseException:
                preview.unlink(missing_ok=True)
                raise
            return project, draft, str(preview)

    def delete(self, project: Project) -> None:
        with closing(self._connect()) as db, db:
            cursor = db.execute(
                'DELETE FROM projects WHERE id = ? AND revision = ?',
                (project.id, project.revision),
            )
            if not cursor.rowcount:
                raise ProjectConflict('The project changed. Refresh the project list.')
