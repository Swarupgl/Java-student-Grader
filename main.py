# ============================================================
#  OOP Grader — Entry Point
#  Copyright (c) 2026 Swarup GL. All Rights Reserved.
#  https://github.com/Swarupgl
# ============================================================
import sys
import os
import traceback
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    try:
        # ── Copyright verification (runs before anything else) ────────────
        from app.utils.copyright import verify, COPYRIGHT_FULL, APP_NAME
        if not verify():
            import tkinter as _tk
            import tkinter.messagebox as _mb
            _r = _tk.Tk(); _r.withdraw()
            _mb.showerror(
                "Integrity Error",
                "Copyright information has been tampered with.\n\n"
                "This application may not function correctly.\n"
                "Original author: Swarup GL — github.com/Swarupgl"
            )
            _r.destroy()
            sys.exit(1)

        from app.gui.main_window import MainWindow
        app = MainWindow()
        app.mainloop()

    except (KeyboardInterrupt, SystemExit):
        pass
    except Exception:
        log = Path(__file__).parent / "crash_log.txt"
        log.write_text(traceback.format_exc(), encoding="utf-8")
        print(f"Crash! See: {log}")
        traceback.print_exc()

    os._exit(0)
