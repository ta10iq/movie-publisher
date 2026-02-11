"""Simple JSON archive storage for published movies."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_DEFAULT_ARCHIVE_FILE = Path("cache") / "archive.json"


def _archive_file() -> Path:
    """Return archive file path from env or default location."""
    custom_path = os.getenv("ARCHIVE_FILE")
    if custom_path:
        return Path(custom_path)
    return _DEFAULT_ARCHIVE_FILE


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def load_archive() -> list[dict[str, Any]]:
    """Load archived movies from disk."""
    path = _archive_file()
    if not path.exists():
        return []

    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("تعذر قراءة الأرشيف: %s", exc)
        return []

    if not isinstance(data, list):
        return []

    clean_data: list[dict[str, Any]] = []
    for item in data:
        if isinstance(item, dict) and item.get("movie_id"):
            clean_data.append(item)

    clean_data.sort(key=lambda item: item.get("published_at", ""), reverse=True)
    return clean_data


def save_archive(entries: list[dict[str, Any]]) -> None:
    """Persist archive entries to disk."""
    path = _archive_file()
    _ensure_parent(path)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(entries, fh, ensure_ascii=False, indent=2)


def archive_movie(movie: dict[str, Any]) -> dict[str, Any]:
    """Store a movie in archive if it does not already exist."""
    movie_id = movie.get("id")
    if not movie_id:
        raise ValueError("Movie must include id")

    entries = load_archive()
    existing = next((item for item in entries if item.get("movie_id") == movie_id), None)
    if existing:
        return existing

    entry = {
        "movie_id": movie_id,
        "title": movie.get("title") or movie.get("name") or "بدون عنوان",
        "poster_path": movie.get("poster_path"),
        "vote_average": movie.get("vote_average"),
        "published_at": datetime.now(timezone.utc).isoformat(),
    }

    entries.insert(0, entry)
    save_archive(entries)
    return entry


def remove_archived_movie(movie_id: int) -> bool:
    """Remove one archived movie by ID."""
    entries = load_archive()
    new_entries = [item for item in entries if item.get("movie_id") != movie_id]

    if len(new_entries) == len(entries):
        return False

    save_archive(new_entries)
    return True


def clear_archive() -> None:
    """Remove all archive records."""
    save_archive([])
