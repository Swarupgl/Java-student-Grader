# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
analyzer.py — Static logic analysis engine.

Analyses Java source code AS TEXT (no compilation needed).
Gives partial credit for correct OOP thinking even in non-compiling code.
"""

import re
from dataclasses import dataclass, field
from typing import Optional

from app.utils.config import RUBRIC, Criterion


# ═══════════════════════════════════════════════════════════════════════════
# Data Classes
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class CriterionResult:
    key: str
    category: str
    description: str
    points_awarded: float
    max_points: float
    passed: bool
    reason: str          # Shown in UI breakdown

@dataclass
class ClassInfo:
    name: str
    parent: Optional[str]
    body: str
    full_text: str       # including 'class X extends Y {'

@dataclass
class AnalysisResult:
    criteria: list[CriterionResult] = field(default_factory=list)
    logic_score: float = 0.0
    classes: dict = field(default_factory=dict)
    opd_class: Optional[ClassInfo] = None
    inp_class: Optional[ClassInfo] = None
    crit_class: Optional[ClassInfo] = None
    base_class: Optional[ClassInfo] = None

    def get_reasons_text(self) -> str:
        lines = []
        for cr in self.criteria:
            icon = "✅" if cr.passed else "❌"
            lines.append(f"{icon}  +{int(cr.points_awarded):2d}/{int(cr.max_points):2d}  {cr.description}")
            lines.append(f"       → {cr.reason}")
        lines.append(f"\n  Logic Score: {self.logic_score:.1f} / 100")
        return "\n".join(lines)

    def failed_criteria(self) -> list[str]:
        return [cr.description for cr in self.criteria if not cr.passed]

    def passed_criteria(self) -> list[str]:
        return [cr.description for cr in self.criteria if cr.passed]


# ═══════════════════════════════════════════════════════════════════════════
# Regex helpers
# ═══════════════════════════════════════════════════════════════════════════

# Class definition: class Foo extends Bar {
RE_CLASS_DEF = re.compile(
    r'\bclass\s+(\w+)(?:\s+extends\s+(\w+))?(?:\s+implements\s+[\w,\s]+)?\s*\{',
    re.IGNORECASE
)

# Bill / display method names
BILL_METHOD_NAMES = re.compile(
    r'\b(?:calculateBill|computeBill|displayInfo|display|bill|Total_Bill|getBill|printBill|showBill)\s*\(',
    re.IGNORECASE
)

# Multiplication pattern (any two identifiers multiplied)
RE_MULTIPLY = re.compile(r'\b(\w+)\s*\*\s*(\w+)\b')

# super() call
RE_SUPER_CALL = re.compile(r'\bsuper\s*\(', re.IGNORECASE)

# @Override
RE_OVERRIDE = re.compile(r'@Override', re.IGNORECASE)

# Polymorphism: <ClassName> <var> = new <SubClass>(
RE_POLYMORPHISM = re.compile(
    r'\b(?:Patient|patient)\s+\w+\s*=\s*new\s+\w+\s*\(',
    re.IGNORECASE
)

# Field declarations: int x; double y; String name;
RE_FIELD_DECL = re.compile(
    r'\b(?:int|double|float|long|String|char|boolean)\s+(\w+)\b',
    re.IGNORECASE
)

# Fuzzy name patterns for identifying classes by role
PAT_BASE     = re.compile(r'^patient$', re.IGNORECASE)
PAT_OPD      = re.compile(r'opd|outpatient|out_patient', re.IGNORECASE)
PAT_INPAT    = re.compile(r'inpatient|in_patient|inp(?!ut)', re.IGNORECASE)
PAT_CRITICAL = re.compile(r'critical', re.IGNORECASE)

# Field-name patterns
PAT_ID       = re.compile(r'\b(?:patientid|patient_id|id|ID)\b', re.IGNORECASE)
PAT_NAME     = re.compile(r'\bname\b', re.IGNORECASE)
PAT_FEE      = re.compile(r'\b(?:fee|fees|consultationfee|consultation_fee|opdfee|charge|charges|consultfee)\b', re.IGNORECASE)
PAT_DAYS     = re.compile(r'\b(?:days|noofdays|no_of_days|numberofdays|num_days|numdays)\b', re.IGNORECASE)
PAT_ROOM     = re.compile(r'\b(?:roomcharge|room_charge|roomchargeperday|room_charges|roomcharges|roomcost|roomprice|room|charge(?!s?perday|d)|RoomCharges)\b', re.IGNORECASE)
PAT_ICU      = re.compile(r'\b(?:icucharge|icu_charge|icucharges|icu_charges|icuchargeperday|icu|icucost)\b', re.IGNORECASE)


# ═══════════════════════════════════════════════════════════════════════════
# Class body extractor
# ═══════════════════════════════════════════════════════════════════════════

def extract_classes(source: str) -> dict[str, ClassInfo]:
    """Extract all class definitions with their bodies."""
    classes: dict[str, ClassInfo] = {}
    for match in RE_CLASS_DEF.finditer(source):
        name   = match.group(1)
        parent = match.group(2)

        # Find matching closing brace
        start = match.end() - 1   # position of opening '{'
        depth = 0
        body  = ""
        for i, ch in enumerate(source[start:], start):
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    body = source[start + 1: i]
                    break

        classes[name] = ClassInfo(
            name=name,
            parent=parent,
            body=body,
            full_text=match.group(0),
        )
    return classes


def find_role_class(classes: dict[str, ClassInfo], pattern: re.Pattern) -> Optional[ClassInfo]:
    """Find the first class whose name matches a role pattern."""
    for name, cls in classes.items():
        if pattern.search(name):
            return cls
    return None


def find_base_patient(classes: dict[str, ClassInfo]) -> Optional[ClassInfo]:
    """Find the base Patient class (any class named Patient/patient)."""
    # First: exact 'Patient' or 'patient'
    for name, cls in classes.items():
        if PAT_BASE.match(name):
            return cls
    # Fallback: any class that multiple others extend
    parents = [c.parent for c in classes.values() if c.parent]
    from collections import Counter
    most_common = Counter(parents).most_common(1)
    if most_common and most_common[0][1] >= 2:
        parent_name = most_common[0][0]
        if parent_name and parent_name in classes:
            return classes[parent_name]
    return None


def has_bill_method(class_body: str) -> bool:
    return bool(BILL_METHOD_NAMES.search(class_body))


def extract_method_body(class_body: str, method_pattern: re.Pattern) -> str:
    """Extract the body of a method matching method_pattern."""
    m = method_pattern.search(class_body)
    if not m:
        return ""
    start = m.end() - 1  # opening paren
    # Find matching ')'
    depth = 0
    i = start
    for i, ch in enumerate(class_body[start:], start):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                break
    # Now find the method body between { }
    rest = class_body[i:]
    brace = rest.find('{')
    if brace == -1:
        return ""
    start_body = i + brace
    depth = 0
    for j, ch in enumerate(class_body[start_body:], start_body):
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return class_body[start_body + 1: j]
    return ""


# ═══════════════════════════════════════════════════════════════════════════
# Individual Criterion Checkers
# ═══════════════════════════════════════════════════════════════════════════

def _check(key, passed, reason, max_pts) -> CriterionResult:
    crit = next((c for c in RUBRIC if c.key == key), None)
    pts = max_pts if passed else 0
    return CriterionResult(
        key=key,
        category=crit.category if crit else "",
        description=crit.description if crit else key,
        points_awarded=pts,
        max_points=max_pts,
        passed=passed,
        reason=reason,
    )


def chk_has_patient_class(classes, base: Optional[ClassInfo]):
    if base:
        return _check("has_patient_class", True,
                      f"Found base class: '{base.name}'", 5)
    return _check("has_patient_class", False,
                  "No Patient/base class found. Expected a class named 'Patient' or similar.", 5)


def chk_opd_extends_patient(opd: Optional[ClassInfo], base: Optional[ClassInfo]):
    if opd and base and opd.parent and opd.parent.lower() == (base.name if base else "").lower():
        return _check("opd_extends_patient", True,
                      f"'{opd.name}' correctly extends '{base.name}'", 8)
    if opd and opd.parent:
        return _check("opd_extends_patient", False,
                      f"'{opd.name}' extends '{opd.parent}' but expected to extend '{base.name if base else 'Patient'}'", 8)
    if opd:
        return _check("opd_extends_patient", False,
                      f"'{opd.name}' was found but does not extend any class.", 8)
    return _check("opd_extends_patient", False,
                  "OPDPatient class not found (should be named OPDPatient or similar).", 8)


def chk_inp_extends_patient(inp: Optional[ClassInfo], base: Optional[ClassInfo]):
    if inp and base and inp.parent and inp.parent.lower() == (base.name if base else "").lower():
        return _check("inpatient_extends_patient", True,
                      f"'{inp.name}' correctly extends '{base.name}'", 8)
    if inp and inp.parent:
        return _check("inpatient_extends_patient", False,
                      f"'{inp.name}' extends '{inp.parent}', expected '{base.name if base else 'Patient'}'", 8)
    if inp:
        return _check("inpatient_extends_patient", False,
                      f"'{inp.name}' was found but does not extend any class.", 8)
    return _check("inpatient_extends_patient", False,
                  "InPatient class not found (should be named InPatient or similar).", 8)


def chk_critical_extends_inpatient(crit: Optional[ClassInfo], inp: Optional[ClassInfo]):
    if crit and inp and crit.parent and crit.parent.lower() == (inp.name if inp else "").lower():
        return _check("critical_extends_inpatient", True,
                      f"'{crit.name}' extends '{inp.name}' — multilevel inheritance ✓", 9)
    if crit and crit.parent:
        return _check("critical_extends_inpatient", False,
                      f"'{crit.name}' extends '{crit.parent}', should extend InPatient class '{inp.name if inp else 'InPatient'}'", 9)
    if crit:
        return _check("critical_extends_inpatient", False,
                      f"CriticalPatient found but does not use inheritance.", 9)
    return _check("critical_extends_inpatient", False,
                  "CriticalPatient class not found (should be named CriticalPatient).", 9)


def chk_id_name_fields(base: Optional[ClassInfo]):
    if not base:
        return _check("has_id_name_fields", False,
                      "Cannot check — base Patient class not found.", 5)
    body = base.body
    has_id   = bool(PAT_ID.search(body))
    has_name = bool(PAT_NAME.search(body))
    if has_id and has_name:
        return _check("has_id_name_fields", True,
                      f"Both patientID and name fields found in '{base.name}'.", 5)
    missing = []
    if not has_id:   missing.append("patientID")
    if not has_name: missing.append("name")
    return _check("has_id_name_fields", False,
                  f"Missing field(s) in base class: {', '.join(missing)}", 5)


def chk_fee_field(opd: Optional[ClassInfo]):
    if not opd:
        return _check("has_fee_field", False, "OPDPatient class not found.", 5)
    if PAT_FEE.search(opd.body):
        return _check("has_fee_field", True,
                      f"Consultation/fee field found in '{opd.name}'.", 5)
    return _check("has_fee_field", False,
                  f"No fee/consultation field found in '{opd.name}'. Expected consultationFee or similar.", 5)


def chk_days_room_fields(inp: Optional[ClassInfo]):
    if not inp:
        return _check("has_days_room_fields", False, "InPatient class not found.", 5)
    has_days = bool(PAT_DAYS.search(inp.body))
    has_room = bool(PAT_ROOM.search(inp.body))
    if has_days and has_room:
        return _check("has_days_room_fields", True,
                      f"Both 'days' and 'roomCharge' fields found in '{inp.name}'.", 5)
    missing = []
    if not has_days: missing.append("days/numberOfDays")
    if not has_room: missing.append("roomCharge/roomChargePerDay")
    return _check("has_days_room_fields", False,
                  f"Missing in '{inp.name}': {', '.join(missing)}", 5)


def chk_icu_field(crit: Optional[ClassInfo]):
    if not crit:
        return _check("has_icu_field", False, "CriticalPatient class not found.", 5)
    if PAT_ICU.search(crit.body) or PAT_ICU.search(crit.body.lower()):
        return _check("has_icu_field", True,
                      f"ICU charge field found in '{crit.name}'.", 5)
    return _check("has_icu_field", False,
                  f"No ICU charge field found in '{crit.name}'. Expected icuCharges, ICUCharge, or similar.", 5)


def chk_bill_method(cls: Optional[ClassInfo], role: str, key: str, pts: int):
    if not cls:
        return _check(key, False, f"{role} class not found.", pts)
    if has_bill_method(cls.body):
        return _check(key, True,
                      f"Bill/display method found in '{cls.name}'.", pts)
    return _check(key, False,
                  f"No bill/display method in '{cls.name}'. Expected calculateBill(), display(), or similar.", pts)


def chk_opd_formula(opd: Optional[ClassInfo]):
    if not opd or not has_bill_method(opd.body):
        return _check("opd_formula_correct", False,
                      "Cannot check OPD formula — method not found.", 5)
    body = opd.body
    # OPD bill should NOT multiply by days
    multiplies_with_days = bool(re.search(
        r'(?:days|noOfDays|numberOfDays)\s*\*|\*\s*(?:days|noOfDays|numberOfDays)',
        body, re.IGNORECASE
    ))
    has_fee_ref = bool(PAT_FEE.search(body))
    if has_fee_ref and not multiplies_with_days:
        return _check("opd_formula_correct", True,
                      f"OPD bill uses fee only (no day-based multiplication). ✓", 5)
    if multiplies_with_days:
        return _check("opd_formula_correct", False,
                      "OPD bill incorrectly multiplies by days. OPD is a one-time consultation fee.", 5)
    return _check("opd_formula_correct", False,
                  "OPD bill formula unclear — could not find fee reference in bill method.", 5)


def chk_inp_formula(inp: Optional[ClassInfo]):
    if not inp or not has_bill_method(inp.body):
        return _check("inp_formula_correct", False,
                      "Cannot check InPatient formula — method not found.", 5)
    body = inp.body
    has_days  = bool(PAT_DAYS.search(body))
    has_room  = bool(PAT_ROOM.search(body))
    has_mult  = bool(RE_MULTIPLY.search(body))
    if has_days and has_room and has_mult:
        return _check("inp_formula_correct", True,
                      "InPatient bill uses days × roomCharge. ✓", 5)
    if has_mult and (has_days or has_room):
        return _check("inp_formula_correct", False,
                      f"Partial: multiplication found but missing {'days' if not has_days else 'roomCharge'} reference.", 5)
    return _check("inp_formula_correct", False,
                  "InPatient bill formula incorrect. Expected: days × roomCharge.", 5)


def chk_crit_formula(crit: Optional[ClassInfo], inp: Optional[ClassInfo]):
    if not crit or not has_bill_method(crit.body):
        return _check("crit_formula_correct", False,
                      "Cannot check CriticalPatient formula — method not found.", 10)
    body = crit.body
    # Also include InPatient body since fields may be inherited
    combined = body + (inp.body if inp else "")

    has_days  = bool(PAT_DAYS.search(combined))
    has_room  = bool(PAT_ROOM.search(combined))
    has_icu   = bool(PAT_ICU.search(combined) or PAT_ICU.search(combined.lower()))
    mult_ops  = RE_MULTIPLY.findall(body)
    num_mults = len(mult_ops)

    # Strategy 1: 2+ multiplications in bill method (days*room + days*icu)
    if num_mults >= 2 and has_icu:
        return _check("crit_formula_correct", True,
                      f"CriticalPatient uses two multiplications (days×room + days×ICU). ✓", 10)
    # Strategy 2: 1 multiplication + addition pattern with ICU field
    if num_mults >= 1 and has_icu and has_days:
        # Check for addition inside multiplication or vice versa
        has_addition = bool(re.search(r'\w+\s*\+\s*\w+', body))
        if has_addition:
            return _check("crit_formula_correct", True,
                          f"CriticalPatient bill uses days × (room + ICU). ✓", 10)
    # Strategy 3: references all 3 (days, room, ICU) even if formula is off
    if has_days and has_icu:
        return _check("crit_formula_correct", False,
                      "ICU and days fields referenced but formula may be wrong. "
                      "Expected: days × (roomCharge + ICUCharge) or days×room + days×ICU.", 10)
    if has_icu:
        return _check("crit_formula_correct", False,
                      "ICU field referenced but days not used in formula.", 10)
    return _check("crit_formula_correct", False,
                  "CriticalPatient formula is wrong or missing. "
                  "Expected: bill = days × (roomCharge + ICUCharge).", 10)


def chk_super(source: str):
    if RE_SUPER_CALL.search(source):
        return _check("uses_super", True,
                      "super() call found — subclass constructors correctly call parent.", 5)
    return _check("uses_super", False,
                  "No super() call found. Subclass constructors should call super(patientID, name).", 5)


def chk_override(source: str, classes: dict):
    has_annotation = bool(RE_OVERRIDE.search(source))
    # Check if bill method appears in both parent and child
    method_names = re.findall(
        r'\b(calculateBill|computeBill|display|bill|Total_Bill)\s*\(', source, re.IGNORECASE)
    has_repeated = len(set(n.lower() for n in method_names)) == 1 and len(method_names) >= 2
    if has_annotation:
        return _check("uses_override", True,
                      "@Override annotation used. ✓", 5)
    if has_repeated:
        return _check("uses_override", True,
                      f"Method '{method_names[0]}' overridden in multiple classes (no @Override annotation, but override implemented).", 5)
    return _check("uses_override", False,
                  "No method overriding detected. Add @Override to subclass bill/display methods.", 5)


def chk_polymorphism(source: str):
    if RE_POLYMORPHISM.search(source):
        return _check("uses_polymorphism", True,
                      "Polymorphism demonstrated: Patient reference holds OPDPatient/InPatient/CriticalPatient object. ✓", 5)
    # Broader check
    broader = re.search(
        r'\b(\w+)\s+(\w+)\s*=\s*new\s+\1\b', source,
        re.IGNORECASE
    )
    if broader:
        return _check("uses_polymorphism", False,
                      "Variable declared as same type as object (not polymorphism). "
                      "Try: Patient p = new OPDPatient(...)", 5)
    return _check("uses_polymorphism", False,
                  "No polymorphism detected. Use a Patient-type reference to hold subclass objects.", 5)


# ═══════════════════════════════════════════════════════════════════════════
# Main Analysis Entry Point
# ═══════════════════════════════════════════════════════════════════════════

def analyze(source: str) -> AnalysisResult:
    """
    Run full static analysis on Java source code.
    Returns an AnalysisResult with per-criterion scores and reasons.
    """
    result = AnalysisResult()

    # ── Parse class structure ─────────────────────────────────────────────
    classes = extract_classes(source)
    result.classes = classes

    # Identify roles
    base  = find_base_patient(classes)
    opd   = find_role_class(classes, PAT_OPD)
    inp   = find_role_class(classes, PAT_INPAT)
    crit  = find_role_class(classes, PAT_CRITICAL)

    result.base_class = base
    result.opd_class  = opd
    result.inp_class  = inp
    result.crit_class = crit

    # ── Run all criteria ──────────────────────────────────────────────────
    criteria = [
        # Class Hierarchy
        chk_has_patient_class(classes, base),
        chk_opd_extends_patient(opd, base),
        chk_inp_extends_patient(inp, base),
        chk_critical_extends_inpatient(crit, inp),
        # Data Members
        chk_id_name_fields(base),
        chk_fee_field(opd),
        chk_days_room_fields(inp),
        chk_icu_field(crit),
        # Methods
        chk_bill_method(opd,  "OPDPatient",      "has_opd_bill_method",  5),
        chk_bill_method(inp,  "InPatient",        "has_inp_bill_method",  5),
        chk_bill_method(crit, "CriticalPatient",  "has_crit_bill_method", 5),
        chk_opd_formula(opd),
        chk_inp_formula(inp),
        chk_crit_formula(crit, inp),
        # OOP Concepts
        chk_super(source),
        chk_override(source, classes),
        chk_polymorphism(source),
    ]

    result.criteria = criteria
    result.logic_score = round(sum(c.points_awarded for c in criteria), 2)
    return result
