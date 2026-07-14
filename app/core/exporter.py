# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
exporter.py — Exports grading results to CSV.
"""
import csv
from pathlib import Path
from typing import List

from app.utils.config import RESULTS_CSV


CSV_COLUMNS = [
    "Roll No", "Student Name", "File",
    "Compiled",
    "OPD Bill (500)", "InPatient Bill (5000)", "CriticalPatient Bill (10500)",
    "Logic Score (/100)", "Execution Score (/100)", "Final Score",
    "Grade",
    "Logic: Class Hierarchy (/30)", "Logic: Data Members (/20)",
    "Logic: Methods & Formulae (/35)", "Logic: OOP Concepts (/15)",
    "Key Reasons",
]


def _category_score(analysis, category: str) -> float:
    if not analysis:
        return 0.0
    return sum(
        c.points_awarded for c in analysis.criteria if c.category == category
    )


def _build_rows(results) -> list[dict]:
    rows = []
    for sr in results:
        ex = sr.execution
        an = sr.analysis
        rows.append({
            "Roll No":             sr.roll_no,
            "Student Name":        sr.student_name,
            "File":                sr.java_file.name,
            "Compiled":            "Yes" if (ex and ex.compiled) else "No",
            "OPD Bill (500)":      "Pass" if (ex and ex.opd_pass)  else ("N/A" if not ex or not ex.compiled else "Fail"),
            "InPatient Bill (5000)":       "Pass" if (ex and ex.inp_pass)  else ("N/A" if not ex or not ex.compiled else "Fail"),
            "CriticalPatient Bill (10500)": "Pass" if (ex and ex.crit_pass) else ("N/A" if not ex or not ex.compiled else "Fail"),
            "Logic Score (/100)":  f"{sr.logic_score:.1f}",
            "Execution Score (/100)": f"{sr.exec_score:.1f}",
            "Final Score":         f"{sr.final_score:.1f}",
            "Grade":               sr.grade,
            "Logic: Class Hierarchy (/30)":    f"{_category_score(an, 'Class Hierarchy'):.0f}",
            "Logic: Data Members (/20)":        f"{_category_score(an, 'Data Members'):.0f}",
            "Logic: Methods & Formulae (/35)":  f"{_category_score(an, 'Methods & Formulae'):.0f}",
            "Logic: OOP Concepts (/15)":        f"{_category_score(an, 'OOP Concepts'):.0f}",
            "Key Reasons":         sr.short_reasons(),
        })
    return rows


def _write_csv(path: Path, rows: list[dict]) -> str:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return str(path)


def write(results, folder: Path) -> str:
    """
    Write results to CSV. If the default file is locked (e.g. open in Excel),
    automatically saves with a timestamp suffix. Falls back to Desktop if the
    whole folder is not writable.
    """
    from datetime import datetime

    rows = _build_rows(results)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # 1. Try the standard filename in the student folder
    primary = folder / RESULTS_CSV
    try:
        return _write_csv(primary, rows)
    except PermissionError:
        pass

    # 2. File is locked — try a timestamped name in the same folder
    stamped = folder / f"oop_results_{stamp}.csv"
    try:
        return _write_csv(stamped, rows)
    except PermissionError:
        pass

    # 3. Fall back to user's Desktop
    desktop = Path.home() / "Desktop" / f"oop_results_{stamp}.csv"
    return _write_csv(desktop, rows)
