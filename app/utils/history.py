# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
history.py — Save and load past grading sessions.
"""
import json
from datetime import datetime
from pathlib import Path

_HISTORY_FILE = Path.home() / ".oop_grader" / "history.json"


def _ensure():
    _HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not _HISTORY_FILE.exists():
        _HISTORY_FILE.write_text("[]", encoding="utf-8")


def load() -> list[dict]:
    _ensure()
    try:
        data = json.loads(_HISTORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_session(folder: str, total: int, compiled: int, avg: float, csv_path: str):
    _ensure()
    sessions = load()
    sessions.insert(0, {
        "date":     datetime.now().strftime("%Y-%m-%d %H:%M"),
        "folder":   folder,
        "total":    total,
        "compiled": compiled,
        "avg":      round(avg, 1),
        "csv":      csv_path,
    })
    # Keep last 50 sessions
    _HISTORY_FILE.write_text(json.dumps(sessions[:50], indent=2), encoding="utf-8")
