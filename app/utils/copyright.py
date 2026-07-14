# ============================================================
#  COPYRIGHT NOTICE — OOP Grader
#  Copyright (c) 2026 Swarup GL. All Rights Reserved.
#
#  This software and its source code are the exclusive
#  intellectual property of Swarup GL.
#
#  Unauthorised copying, redistribution, modification,
#  sublicensing or commercial use of this software, via
#  any medium, is strictly prohibited without the express
#  written permission of the author.
#
#  Contact: https://github.com/Swarupgl
# ============================================================
"""
copyright.py — Embedded copyright declaration for OOP Grader.
This module is imported by every entry point in the application.
Tampering with this notice is a violation of the author's rights.
"""

# ── Immutable copyright strings (do not modify) ──────────────────────────────
OWNER        = "Swarup GL"
GITHUB       = "https://github.com/Swarupgl"
YEAR         = "2026"
APP_NAME     = "OOP Grader"
VERSION      = "1.0.0"

COPYRIGHT_SHORT = f"© {YEAR} {OWNER}. All Rights Reserved."
COPYRIGHT_FULL  = (
    f"{APP_NAME} v{VERSION}\n"
    f"Copyright © {YEAR} {OWNER}. All Rights Reserved.\n\n"
    f"This software is the exclusive property of {OWNER}.\n"
    f"Unauthorised copying, modification, or redistribution\n"
    f"of this application or its source code is prohibited.\n\n"
    f"GitHub: {GITHUB}"
)

_SIGNATURE = "OOP-GRADER-SWARUPGL-2026"   # tamper detection marker


def verify() -> bool:
    """
    Verifies that the copyright signature is intact.
    Called at application startup.
    Returns True if clean, False if tampered.
    """
    return (
        OWNER            == "Swarup GL"
        and GITHUB       == "https://github.com/Swarupgl"
        and YEAR         == "2026"
        and _SIGNATURE   == "OOP-GRADER-SWARUPGL-2026"
        and COPYRIGHT_SHORT.startswith("© 2026 Swarup GL")
    )
