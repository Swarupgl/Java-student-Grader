# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
grader.py — Orchestrates scanning, analysis, compilation, and final scoring.
"""
import re
import threading
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from app.core.analyzer import AnalysisResult, analyze
from app.core.compiler import ExecResult, run as compile_run
from app.utils.config import (
    COMPILE_OUT_DIR, get_grade, RUBRIC_TOTAL, EXEC_TOTAL
)
from app.utils.logger import logger


# ═══════════════════════════════════════════════════════════════════════════
# Student result dataclass
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class StudentResult:
    index: int
    roll_no: str
    student_name: str
    java_file: Path
    source_code: str

    # Scores
    logic_score: float = 0.0
    exec_score:  float = 0.0
    final_score: float = 0.0
    grade: str = "F"

    # Detail objects
    analysis: Optional[AnalysisResult] = None
    execution: Optional[ExecResult]    = None

    # Status
    status_tag: str = "error"    # "success" | "partial" | "warning" | "error"

    def compute_final(self, logic_w: float, exec_w: float):
        """Recompute final score from weights (0–100 each)."""
        lw = logic_w / 100.0
        ew = exec_w  / 100.0
        self.final_score = round(self.logic_score * lw + self.exec_score * ew, 1)
        self.grade = get_grade(self.final_score)
        if self.final_score >= 80:
            self.status_tag = "success"
        elif self.final_score >= 50:
            self.status_tag = "partial"
        elif self.final_score >= 20:
            self.status_tag = "warning"
        else:
            self.status_tag = "error"

    def short_reasons(self) -> str:
        """One-line summary of key issues/passes for CSV."""
        if not self.analysis:
            return "Not analyzed"
        failed = self.analysis.failed_criteria()
        passed = self.analysis.passed_criteria()
        parts = []
        if failed:
            parts.append(f"Missing: {'; '.join(failed[:3])}")
        if self.execution and not self.execution.compiled:
            parts.append("Compile error")
        return " | ".join(parts) if parts else "All checks passed"


# ═══════════════════════════════════════════════════════════════════════════
# File scanner / roll-name extractor
# ═══════════════════════════════════════════════════════════════════════════

_ROLL_RE = re.compile(r'([A-Za-z]{2,4}\d{2}[Bb]\d{4})', re.IGNORECASE)
_SKIP_RE = re.compile(r'^[._]')

def _parse_roll_name(java_file: Path) -> tuple[str, str]:
    stem = java_file.stem
    m = _ROLL_RE.match(stem)
    roll = m.group(1).upper() if m else stem[:12]
    rest = _ROLL_RE.sub("", stem)
    rest = re.sub(r'[_\-](q1|q_1|midlab|midsem.*|que.*|question.*|updated.*)',
                  "", rest, flags=re.IGNORECASE)
    name = rest.strip("_- ").replace("_", " ").strip() or roll
    return roll, name

def discover_files(folder: Path) -> list[Path]:
    files = []
    for f in sorted(folder.iterdir()):
        if f.suffix.lower() != ".java":
            continue
        if _SKIP_RE.match(f.name):
            continue
        files.append(f)
    return files


# ═══════════════════════════════════════════════════════════════════════════
# GraderWorker
# ═══════════════════════════════════════════════════════════════════════════

class GraderWorker:
    """
    Runs in a daemon thread. Emits per-student results via on_result callback.
    """

    def __init__(
        self,
        folder: Path,
        logic_weight: float,
        exec_weight: float,
        on_result: Callable[[StudentResult], None],
        on_finish: Callable[[list[StudentResult]], None],
        stop_event: threading.Event,
    ):
        self.folder       = folder
        self.logic_weight = logic_weight
        self.exec_weight  = exec_weight
        self.on_result    = on_result
        self.on_finish    = on_finish
        self.stop_event   = stop_event
        self.out_dir      = folder / COMPILE_OUT_DIR

    def run(self):
        logger.header("=" * 62)
        logger.header("  SMART OOP GRADER  —  Hospital Patient Billing System")
        logger.header("=" * 62)

        files = discover_files(self.folder)
        if not files:
            logger.error("No .java files found in the selected directory.")
            self.on_finish([])
            return

        logger.info(f"Found {len(files)} .java files to grade.")
        logger.info(f"Logic weight: {self.logic_weight:.0f}%  |  Exec weight: {self.exec_weight:.0f}%")
        logger.info("-" * 62)

        results = []
        for idx, java_file in enumerate(files, 1):
            if self.stop_event.is_set():
                logger.warning("Grading cancelled.")
                break

            roll, name = _parse_roll_name(java_file)
            logger.info(f"[{idx:3d}/{len(files)}]  {roll:<14s}  {java_file.name}")

            # Read source
            try:
                source = java_file.read_text(encoding="utf-8", errors="replace")
            except Exception as e:
                logger.error(f"  Cannot read file: {e}")
                continue

            sr = StudentResult(
                index=idx, roll_no=roll, student_name=name,
                java_file=java_file, source_code=source,
            )

            # ── Static analysis (always) ──────────────────────────────
            sr.analysis    = analyze(source)
            sr.logic_score = sr.analysis.logic_score

            # ── Compile + run ─────────────────────────────────────────
            student_out = self.out_dir / roll
            sr.execution  = compile_run(java_file, student_out)
            sr.exec_score = sr.execution.exec_score

            # ── Final score ───────────────────────────────────────────
            sr.compute_final(self.logic_weight, self.exec_weight)

            # ── Log ───────────────────────────────────────────────────
            comp_sym = "✅" if sr.execution.compiled else "❌"
            logger.detail(
                f"  {comp_sym} Compiled | Logic: {sr.logic_score:.0f}/100 "
                f"| Exec: {sr.exec_score:.0f}/100 "
                f"→ Final: {sr.final_score:.1f} [{sr.grade}]"
            )

            results.append(sr)
            self.on_result(sr)

        # ── Cleanup ───────────────────────────────────────────────────
        if self.out_dir.exists():
            shutil.rmtree(self.out_dir, ignore_errors=True)

        # ── Summary ───────────────────────────────────────────────────
        if results:
            scores = [r.final_score for r in results]
            compiled = sum(1 for r in results if r.execution and r.execution.compiled)
            full_marks = sum(1 for s in scores if s >= 90)
            logger.header("-" * 62)
            logger.header(f"  DONE  |  {len(results)} students graded")
            logger.success(f"  Compiled OK : {compiled}")
            logger.success(f"  Grade A/A+  : {full_marks}")
            logger.info(   f"  Average     : {sum(scores)/len(scores):.1f}/100")
            logger.header("=" * 62)

        self.on_finish(results)
