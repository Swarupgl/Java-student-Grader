# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
compiler.py — Java compilation and execution via subprocess.
"""
import re
import subprocess
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

from app.utils.config import JAVAC, JAVA, TIMEOUT_SEC, EXPECTED_BILLS
from app.utils.config import (
    EXEC_COMPILE_PTS, EXEC_OPD_PTS, EXEC_INP_PTS, EXEC_CRIT_PTS
)


@dataclass
class ExecResult:
    compiled: bool
    compile_error: str
    stdout: str
    stderr: str
    opd_pass: bool
    inp_pass: bool
    crit_pass: bool
    exec_score: float
    reasons: list[str]

    def tests_passed(self) -> int:
        return sum([self.opd_pass, self.inp_pass, self.crit_pass])


_RE_BILL_CHECK = {
    "OPD_500":    re.compile(r"(?<!\d)500(?!\d)"),
    "InP_5000":   re.compile(r"(?<!\d)5000(?!\d)"),
    "Crit_10500": re.compile(r"(?<!\d)10500(?!\d)"),
}

def _find_main_class(java_file: Path) -> Optional[str]:
    source = java_file.read_text(encoding="utf-8", errors="replace")
    # 1. public class
    m = re.search(r'\bpublic\s+class\s+(\w+)', source)
    if m:
        return m.group(1)
    # 2. class with main method
    classes = re.findall(r'\bclass\s+(\w+)', source)
    for cls in classes:
        if re.search(
            rf'\bclass\s+{cls}\b.*?public\s+static\s+void\s+main',
            source, re.DOTALL
        ):
            return cls
    return classes[-1] if classes else None


def run(java_file: Path, out_dir: Path) -> ExecResult:
    out_dir.mkdir(parents=True, exist_ok=True)
    reasons: list[str] = []

    # ── Compile ───────────────────────────────────────────────────────────
    cmd_c = [JAVAC, "-encoding", "UTF-8", "-d", str(out_dir), str(java_file)]
    try:
        r = subprocess.run(
            cmd_c, capture_output=True, text=True,
            timeout=TIMEOUT_SEC, encoding="utf-8", errors="replace"
        )
        compiled = r.returncode == 0
        compile_err = r.stderr.strip() if not compiled else ""
    except FileNotFoundError:
        return ExecResult(
            compiled=False, compile_error="javac not found in PATH",
            stdout="", stderr="", opd_pass=False, inp_pass=False,
            crit_pass=False, exec_score=0,
            reasons=["❌ javac executable not found — check JDK path"]
        )
    except Exception as e:
        return ExecResult(
            compiled=False, compile_error=str(e),
            stdout="", stderr="", opd_pass=False, inp_pass=False,
            crit_pass=False, exec_score=0,
            reasons=[f"❌ Compile error: {e}"]
        )

    if not compiled:
        # Extract first meaningful error line
        err_lines = [l.strip() for l in compile_err.split('\n') if 'error:' in l.lower()]
        first_err = err_lines[0] if err_lines else compile_err[:200]
        reasons.append(f"❌ Compilation FAILED: {first_err}")
        return ExecResult(
            compiled=False, compile_error=compile_err,
            stdout="", stderr="", opd_pass=False, inp_pass=False,
            crit_pass=False, exec_score=0, reasons=reasons
        )

    reasons.append(f"✅ +{EXEC_COMPILE_PTS}pts  Compiled successfully")

    # ── Find + run main class ─────────────────────────────────────────────
    main_class = _find_main_class(java_file)
    if not main_class:
        reasons.append("❌ Cannot find main class to run")
        return ExecResult(
            compiled=True, compile_error="",
            stdout="", stderr="", opd_pass=False, inp_pass=False,
            crit_pass=False, exec_score=EXEC_COMPILE_PTS, reasons=reasons
        )

    cmd_r = [JAVA, "-cp", str(out_dir), main_class]
    try:
        r2 = subprocess.run(
            cmd_r, capture_output=True, text=True,
            timeout=TIMEOUT_SEC, encoding="utf-8", errors="replace"
        )
        stdout = r2.stdout
        stderr = r2.stderr
    except subprocess.TimeoutExpired:
        reasons.append("❌ Program timed out (infinite loop?)")
        return ExecResult(
            compiled=True, compile_error="",
            stdout="", stderr="TIMEOUT", opd_pass=False, inp_pass=False,
            crit_pass=False, exec_score=EXEC_COMPILE_PTS, reasons=reasons
        )
    except Exception as e:
        reasons.append(f"❌ Runtime error: {e}")
        return ExecResult(
            compiled=True, compile_error="",
            stdout="", stderr=str(e), opd_pass=False, inp_pass=False,
            crit_pass=False, exec_score=EXEC_COMPILE_PTS, reasons=reasons
        )

    output = stdout + stderr

    # ── Check expected values ─────────────────────────────────────────────
    opd_pass  = bool(_RE_BILL_CHECK["OPD_500"].search(output))
    inp_pass  = bool(_RE_BILL_CHECK["InP_5000"].search(output))
    crit_pass = bool(_RE_BILL_CHECK["Crit_10500"].search(output))

    if opd_pass:
        reasons.append(f"✅ +{EXEC_OPD_PTS}pts  OPD bill = 500 ✓")
    else:
        reasons.append(f"❌ +0pts   OPD bill not found in output (expected 500)")

    if inp_pass:
        reasons.append(f"✅ +{EXEC_INP_PTS}pts  InPatient bill = 5000 ✓")
    else:
        reasons.append(f"❌ +0pts   InPatient bill not found (expected 5000)")

    if crit_pass:
        reasons.append(f"✅ +{EXEC_CRIT_PTS}pts  CriticalPatient bill = 10500 ✓")
    else:
        reasons.append(f"❌ +0pts   CriticalPatient bill not found (expected 10500)")

    score = (
        EXEC_COMPILE_PTS +
        (EXEC_OPD_PTS   if opd_pass  else 0) +
        (EXEC_INP_PTS   if inp_pass  else 0) +
        (EXEC_CRIT_PTS  if crit_pass else 0)
    )

    return ExecResult(
        compiled=True, compile_error="",
        stdout=stdout, stderr=stderr,
        opd_pass=opd_pass, inp_pass=inp_pass, crit_pass=crit_pass,
        exec_score=float(score), reasons=reasons
    )
