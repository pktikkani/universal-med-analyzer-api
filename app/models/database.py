"""Database operations for Turso."""

import json
import logging
from datetime import datetime
from typing import Any
from libsql_client import create_client_sync

from ..config import settings

logger = logging.getLogger(__name__)


class Database:
    """Turso database manager."""

    def __init__(self):
        """Initialize database connection."""
        try:
            # Convert libsql:// to https:// for HTTP connection
            url = settings.database_url.replace("libsql://", "https://")
            self.client = create_client_sync(
                url=url,
                auth_token=settings.turso_token
            )
            self._initialize_schema()
        except Exception as e:
            logger.warning(f"Database initialization failed (non-fatal): {e}")
            logger.warning("Application will continue but database features will be limited")
            self.client = None

    def _initialize_schema(self):
        """Create tables if they don't exist."""
        if not self.client:
            return

        try:
            # Users table
            self.client.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    email TEXT UNIQUE,
                    created_at INTEGER NOT NULL
                )
            """)

            # Analyses table
            self.client.execute("""
                CREATE TABLE IF NOT EXISTS analyses (
                    id TEXT PRIMARY KEY,
                    user_id TEXT,
                    filename TEXT,
                    model_used TEXT NOT NULL,
                    model_key TEXT NOT NULL,
                    confidence_threshold REAL NOT NULL,
                    text_content TEXT NOT NULL,
                    entities_json TEXT NOT NULL,
                    statistics_json TEXT NOT NULL,
                    text_length INTEGER NOT NULL,
                    processing_time_ms REAL NOT NULL,
                    created_at INTEGER NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            """)

            # Create index on user_id for faster queries
            self.client.execute("""
                CREATE INDEX IF NOT EXISTS idx_analyses_user_id
                ON analyses(user_id)
            """)

            logger.info("Database schema initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database schema: {e}")
            raise

    def create_user(self, user_id: str, email: str) -> None:
        """Create a new user."""
        try:
            self.client.execute(
                "INSERT INTO users (id, email, created_at) VALUES (?, ?, ?)",
                [user_id, email, int(datetime.now().timestamp())]
            )
        except Exception as e:
            logger.error(f"Failed to create user: {e}")
            raise

    def save_analysis(
        self,
        analysis_id: str,
        user_id: str | None,
        filename: str | None,
        model_used: str,
        model_key: str,
        confidence_threshold: float,
        text_content: str,
        entities: list[dict[str, Any]],
        statistics: dict[str, Any],
        text_length: int,
        processing_time_ms: float,
    ) -> None:
        """Save analysis results to database."""
        try:
            self.client.execute(
                """
                INSERT INTO analyses (
                    id, user_id, filename, model_used, model_key,
                    confidence_threshold, text_content, entities_json,
                    statistics_json, text_length, processing_time_ms, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    analysis_id,
                    user_id,
                    filename,
                    model_used,
                    model_key,
                    confidence_threshold,
                    text_content,
                    json.dumps(entities),
                    json.dumps(statistics),
                    text_length,
                    processing_time_ms,
                    int(datetime.now().timestamp()),
                ]
            )
            logger.info(f"Saved analysis {analysis_id} to database")
        except Exception as e:
            logger.error(f"Failed to save analysis: {e}")
            raise

    def get_analysis(self, analysis_id: str) -> dict[str, Any] | None:
        """Retrieve analysis by ID."""
        try:
            result = self.client.execute(
                "SELECT * FROM analyses WHERE id = ?",
                [analysis_id]
            )
            if result.rows:
                row = result.rows[0]
                return {
                    "id": row[0],
                    "user_id": row[1],
                    "filename": row[2],
                    "model_used": row[3],
                    "model_key": row[4],
                    "confidence_threshold": row[5],
                    "text_content": row[6],
                    "entities": json.loads(row[7]),
                    "statistics": json.loads(row[8]),
                    "text_length": row[9],
                    "processing_time_ms": row[10],
                    "created_at": row[11],
                }
            return None
        except Exception as e:
            logger.error(f"Failed to retrieve analysis: {e}")
            raise

    def get_user_analyses(
        self, user_id: str, limit: int = 50, offset: int = 0
    ) -> list[dict[str, Any]]:
        """Get all analyses for a user."""
        try:
            result = self.client.execute(
                """
                SELECT id, filename, model_used, confidence_threshold,
                       text_length, created_at
                FROM analyses
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
                """,
                [user_id, limit, offset]
            )

            analyses = []
            for row in result.rows:
                analyses.append({
                    "id": row[0],
                    "filename": row[1],
                    "model_used": row[2],
                    "confidence_threshold": row[3],
                    "text_length": row[4],
                    "created_at": row[5],
                })
            return analyses
        except Exception as e:
            logger.error(f"Failed to retrieve user analyses: {e}")
            raise

    def delete_analysis(self, analysis_id: str) -> bool:
        """Delete an analysis."""
        try:
            self.client.execute(
                "DELETE FROM analyses WHERE id = ?",
                [analysis_id]
            )
            return True
        except Exception as e:
            logger.error(f"Failed to delete analysis: {e}")
            return False


# Global database instance
db = Database()
