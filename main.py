"""
main.py — Entry point for OOP Grader.
Run: python main.py
"""
import sys
import os
import traceback
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    try:
        from app.gui.main_window import MainWindow
        app = MainWindow()
        app.mainloop()
    except (KeyboardInterrupt, SystemExit):
        pass          # normal close / Ctrl+C
    except Exception:
        log = Path(__file__).parent / "crash_log.txt"
        log.write_text(traceback.format_exc(), encoding="utf-8")
        print(f"Crash! See: {log}")
        traceback.print_exc()
    # Always exit 0 — tkinter exits with 1 on Windows on normal close
    os._exit(0)
