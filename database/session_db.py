import sqlite3
import json
import os
from datetime import datetime
from typing import Optional


class SessionDB:
    def __init__(self, db_path: str = "sessions/aiguard.db"):
        self.db_path = db_path
        if db_path != ":memory:":
            os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        self._init_db()

    def _init_db(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    prompt TEXT NOT NULL DEFAULT '',
                    project_path TEXT,
                    timestamp TEXT NOT NULL,
                    risk_score REAL DEFAULT 0.0,
                    files_read TEXT DEFAULT '[]',
                    blocked_attempts TEXT DEFAULT '[]',
                    status TEXT DEFAULT 'active'
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    timestamp TEXT NOT NULL,
                    action TEXT,
                    filepath TEXT,
                    command TEXT,
                    severity TEXT,
                    reason TEXT,
                    metadata TEXT DEFAULT '{}',
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                )
            """)

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def create_session(self, project_path: str = ".") -> int:
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO sessions (project_path, timestamp) VALUES (?, ?)",
                (project_path, datetime.now().isoformat())
            )
            return cur.lastrowid

    def log_file_read(self, session_id: int, file_path: str):
        with self._connect() as conn:
            row = conn.execute(
                "SELECT files_read FROM sessions WHERE id = ?", (session_id,)
            ).fetchone()
            if row:
                files = json.loads(row[0])
                files.append(file_path)
                conn.execute(
                    "UPDATE sessions SET files_read = ? WHERE id = ?",
                    (json.dumps(files), session_id)
                )

    def add_event(self, session_id: int, action: str, filepath: Optional[str] = None,
                  command: Optional[str] = None, severity: str = "MEDIUM",
                  reason: Optional[str] = None, metadata: str = "{}"):
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO events
                   (session_id, timestamp, action, filepath, command, severity, reason, metadata)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (session_id, datetime.now().isoformat(), action, filepath,
                 command, severity, reason, metadata)
            )

    def end_session(self, session_id: int, status: str = "completed"):
        with self._connect() as conn:
            conn.execute(
                "UPDATE sessions SET status = ? WHERE id = ?",
                (status, session_id)
            )
