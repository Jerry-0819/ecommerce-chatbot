from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from typing import Any, Iterable

import psycopg
from psycopg.rows import dict_row


@dataclass
class PostgresMemoryStore:
    dsn: str
    ttl: timedelta = timedelta(days=7)
    default_max_len: int = 30

    def _connect(self):
        return psycopg.connect(self.dsn, autocommit=True, row_factory=dict_row)

    def _touch_session(self, cur, session_id: str) -> None:
        cur.execute(
        """
        INSERT INTO chat_sessions (session_id, expires_at, updated_at)
        VALUES (%s, NOW() + %s, NOW())
        ON CONFLICT (session_id)
        DO UPDATE SET
          updated_at = NOW(),
          expires_at = EXCLUDED.expires_at
        """,
        (session_id, self.ttl),
    )


    def cleanup_expired(self) -> None:
        """
        Deletes expired sessions + their messages.
        Call this periodically (e.g., on app startup or a cron job).
        """
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    DELETE FROM chat_messages m
                    USING chat_sessions s
                    WHERE m.session_id = s.session_id
                      AND s.expires_at <= NOW()
                    """
                )
                cur.execute("DELETE FROM chat_sessions WHERE expires_at <= NOW()")

    def load(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM chat_sessions WHERE session_id=%s AND expires_at > NOW()",
                    (session_id,),
                )
                if cur.fetchone() is None:
                    return []

                cur.execute(
                    """
                    SELECT role, content
                    FROM chat_messages
                    WHERE session_id = %s
                    ORDER BY created_at ASC, id ASC
                    """,
                    (session_id,),
                )
                rows = cur.fetchall()
                return [{"role": r["role"], "content": r["content"]} for r in rows]

    def append(self, session_id: str, role: str, content: str, max_len: int | None = None) -> None:
        if max_len is None:
            max_len = self.default_max_len

        with self._connect() as conn:
            with conn.cursor() as cur:
                self._touch_session(cur, session_id)

                cur.execute(
                    """
                    INSERT INTO chat_messages (session_id, role, content)
                    VALUES (%s, %s, %s)
                    """,
                    (session_id, role, content),
                )

                cur.execute(
                    """
                    WITH ranked AS (
                      SELECT id,
                             ROW_NUMBER() OVER (ORDER BY created_at DESC, id DESC) AS rn
                      FROM chat_messages
                      WHERE session_id = %s
                    )
                    DELETE FROM chat_messages
                    WHERE id IN (SELECT id FROM ranked WHERE rn > %s)
                    """,
                    (session_id, max_len),
                )

    def clear(self, session_id: str | None = None) -> None:
        with self._connect() as conn:
            with conn.cursor() as cur:
                if session_id is None:
                    cur.execute("DELETE FROM chat_messages")
                    cur.execute("DELETE FROM chat_sessions")
                else:
                    cur.execute("DELETE FROM chat_messages WHERE session_id=%s", (session_id,))
                    cur.execute("DELETE FROM chat_sessions WHERE session_id=%s", (session_id,))
