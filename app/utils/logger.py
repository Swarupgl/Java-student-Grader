# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
logger.py — Thread-safe queue-based logger for UI integration.
"""
import queue
import datetime


class UILogger:
    def __init__(self):
        self._q: queue.Queue = queue.Queue()

    def _put(self, msg: str, tag: str):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self._q.put((f"[{ts}] [{tag}]  {msg}\n", tag))

    def info(self, m):    self._put(m, "INFO")
    def success(self, m): self._put(m, "SUCCESS")
    def warning(self, m): self._put(m, "WARNING")
    def error(self, m):   self._put(m, "ERROR")
    def header(self, m):  self._put(m, "HEADER")
    def detail(self, m):  self._put(m, "DETAIL")

    def flush(self, text_widget, tag_colors: dict):
        """Drain queue into a tk.Text widget. Call from UI thread only."""
        try:
            while True:
                text, tag = self._q.get_nowait()
                text_widget.configure(state="normal")
                text_widget.insert("end", text, tag)
                text_widget.see("end")
                text_widget.configure(state="disabled")
        except queue.Empty:
            pass

    def has_pending(self) -> bool:
        return not self._q.empty()


logger = UILogger()
