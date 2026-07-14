# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
config.py — Rubric definition, grade scale, JDK auto-detection, and constants.
"""
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

# ── JDK Auto-Detection ──────────────────────────────────────────────────────
_JDK_CANDIDATES = [
    r"C:\Program Files\JetBrains\PyCharm 2025.2.5\jbr\bin",
    r"C:\Program Files\Android\Android Studio\jbr\bin",
    r"C:\Program Files\Java\jdk-21\bin",
    r"C:\Program Files\Java\jdk-17\bin",
    r"C:\Program Files\Java\jdk-11\bin",
    r"C:\Program Files\Eclipse Adoptium\jdk-21\bin",
    r"C:\Program Files\Eclipse Adoptium\jdk-17\bin",
]

def find_jdk() -> Optional[str]:
    for c in _JDK_CANDIDATES:
        if Path(c, "javac.exe").exists():
            return c
    return None

JDK_BIN  = find_jdk()
JAVAC    = str(Path(JDK_BIN, "javac.exe")) if JDK_BIN else "javac"
JAVA     = str(Path(JDK_BIN, "java.exe"))  if JDK_BIN else "java"

# ── Scoring Defaults ─────────────────────────────────────────────────────────
DEFAULT_LOGIC_WEIGHT = 50   # % weight for logic score
DEFAULT_EXEC_WEIGHT  = 50   # % weight for execution score
TIMEOUT_SEC          = 15

# ── Grade Scale ──────────────────────────────────────────────────────────────
GRADE_SCALE = [
    (90, "A+"),
    (80, "A"),
    (70, "B"),
    (60, "C"),
    (40, "D"),
    (0,  "F"),
]

def get_grade(score: float) -> str:
    for threshold, grade in GRADE_SCALE:
        if score >= threshold:
            return grade
    return "F"

# ── Expected Output Values (Hospital Billing problem) ────────────────────────
EXPECTED_BILLS = {
    "OPD_500":     ("500",   "OPD consultation fee"),
    "InP_5000":    ("5000",  "InPatient (5 days × ₹1000)"),
    "Crit_10500":  ("10500", "CriticalPatient (3 days × ₹3500)"),
}

# ── Rubric ───────────────────────────────────────────────────────────────────
@dataclass
class Criterion:
    key: str
    category: str
    description: str
    max_points: int
    hint: str = ""          # Shown in UI as tooltip / explanation

RUBRIC: list[Criterion] = [
    # ── Class Hierarchy (30 pts) ──────────────────────────────────────────
    Criterion("has_patient_class",
              "Class Hierarchy",
              "Patient / base class defined",
              5,
              "A base class named Patient (or similar) must exist"),
    Criterion("opd_extends_patient",
              "Class Hierarchy",
              "OPDPatient extends Patient",
              8,
              "OPDPatient (or similar) must extend the base Patient class"),
    Criterion("inpatient_extends_patient",
              "Class Hierarchy",
              "InPatient extends Patient",
              8,
              "InPatient (or similar) must extend the base Patient class"),
    Criterion("critical_extends_inpatient",
              "Class Hierarchy",
              "CriticalPatient extends InPatient (multi-level)",
              9,
              "CriticalPatient must extend InPatient — demonstrating multilevel inheritance"),

    # ── Data Members (20 pts) ─────────────────────────────────────────────
    Criterion("has_id_name_fields",
              "Data Members",
              "patientID + name fields in base Patient",
              5,
              "Base class should store patientID (int) and name (String)"),
    Criterion("has_fee_field",
              "Data Members",
              "Consultation fee field in OPDPatient",
              5,
              "OPDPatient must have a field for consultation/OPD fee"),
    Criterion("has_days_room_fields",
              "Data Members",
              "days + roomCharge fields in InPatient",
              5,
              "InPatient must store number of days and daily room charge"),
    Criterion("has_icu_field",
              "Data Members",
              "ICU charge field in CriticalPatient",
              5,
              "CriticalPatient must have a separate ICU charge field"),

    # ── Methods & Formulae (35 pts) ───────────────────────────────────────
    Criterion("has_opd_bill_method",
              "Methods & Formulae",
              "Bill/display method defined in OPDPatient",
              5,
              "OPDPatient must override or define a bill/display/computeBill method"),
    Criterion("has_inp_bill_method",
              "Methods & Formulae",
              "Bill/display method defined in InPatient",
              5,
              "InPatient must override or define a bill/display/computeBill method"),
    Criterion("has_crit_bill_method",
              "Methods & Formulae",
              "Bill/display method defined in CriticalPatient",
              5,
              "CriticalPatient must override or define a bill/display/computeBill method"),
    Criterion("opd_formula_correct",
              "Methods & Formulae",
              "OPD formula: bill = consultationFee only (no days)",
              5,
              "OPD bill should just be the consultation fee — not multiplied by days"),
    Criterion("inp_formula_correct",
              "Methods & Formulae",
              "InPatient formula: bill = days × roomCharge",
              5,
              "Bill = number of days × daily room charge"),
    Criterion("crit_formula_correct",
              "Methods & Formulae",
              "CriticalPatient: bill = days × (roomCharge + ICUCharge)",
              10,
              "Bill = days × (room charge + ICU charge), or days×room + days×ICU"),

    # ── OOP Concepts (15 pts) ─────────────────────────────────────────────
    Criterion("uses_super",
              "OOP Concepts",
              "super() used in subclass constructors",
              5,
              "Constructors in subclasses should call super(id, name)"),
    Criterion("uses_override",
              "OOP Concepts",
              "Method overriding implemented",
              5,
              "@Override annotation or same method signature as parent"),
    Criterion("uses_polymorphism",
              "OOP Concepts",
              "Polymorphism: Patient reference = new OPDPatient(...)",
              5,
              "Using a parent-type reference to hold a subclass object"),
]

RUBRIC_TOTAL = sum(c.max_points for c in RUBRIC)  # Should be 100

# ── Execution Rubric ─────────────────────────────────────────────────────────
EXEC_COMPILE_PTS   = 10
EXEC_OPD_PTS       = 30
EXEC_INP_PTS       = 30
EXEC_CRIT_PTS      = 30
EXEC_TOTAL         = EXEC_COMPILE_PTS + EXEC_OPD_PTS + EXEC_INP_PTS + EXEC_CRIT_PTS

# ── UI Theming (clean VS Code-style dark theme) ──────────────────────────────
COLOR_BG          = "#1E1E1E"   # editor background
COLOR_PANEL       = "#252526"   # sidebar / panels
COLOR_CARD        = "#2D2D30"   # cards / rows
COLOR_BORDER      = "#3E3E42"   # subtle borders
COLOR_PRIMARY     = "#569CD6"   # soft blue accent
COLOR_PRIMARY_H   = "#4E8FC4"   # hover
COLOR_SUCCESS     = "#4EC9B0"   # muted teal (pass)
COLOR_WARNING     = "#CE9178"   # muted orange (partial)
COLOR_ERROR       = "#F44747"   # soft red (fail)
COLOR_INFO        = "#9CDCFE"   # light blue (info)
COLOR_TEXT        = "#D4D4D4"   # main text
COLOR_DIM         = "#808080"   # secondary text
COLOR_HIGHLIGHT   = "#2A2D2E"   # selected row highlight

TAG_COLORS = {
    "INFO":    COLOR_DIM,
    "SUCCESS": COLOR_SUCCESS,
    "WARNING": COLOR_WARNING,
    "ERROR":   COLOR_ERROR,
    "HEADER":  COLOR_PRIMARY,
    "DETAIL":  COLOR_INFO,
}

COMPILE_OUT_DIR = "_oop_compiled"
RESULTS_CSV     = "oop_results.csv"
