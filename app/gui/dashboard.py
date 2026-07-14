# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
dashboard.py — Welcome / history screen shown on app start.
"""
import os
from pathlib import Path

import customtkinter as ctk

from app.utils.config import (
    COLOR_BG, COLOR_PANEL, COLOR_CARD, COLOR_BORDER,
    COLOR_PRIMARY, COLOR_PRIMARY_H, COLOR_SUCCESS, COLOR_ERROR,
    COLOR_WARNING, COLOR_TEXT, COLOR_DIM, COLOR_HIGHLIGHT,
)
from app.utils import history


class Dashboard(ctk.CTkFrame):
    """
    Fullscreen welcome frame shown before grading starts.
    Caller passes on_start(folder) callback which hides this frame
    and opens the main grader view.
    """

    def __init__(self, master, on_start, on_new, **kw):
        super().__init__(master, fg_color=COLOR_BG, corner_radius=0, **kw)
        self._on_start  = on_start   # called with folder path when session selected
        self._on_new    = on_new     # called when "New Session" clicked
        self._build()

    # ──────────────────────────────────────────────────────────────────────────
    def _build(self):
        # ── Header ────────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color=COLOR_PANEL, height=60, corner_radius=0)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        ctk.CTkLabel(
            hdr, text="OOP Grader",
            font=ctk.CTkFont("Segoe UI", 18, "bold"),
            text_color=COLOR_TEXT,
        ).pack(side="left", padx=24, pady=16)

        ctk.CTkLabel(
            hdr, text="Hospital Patient Billing  —  Logic + Execution Scoring",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=COLOR_DIM,
        ).pack(side="left")

        ctk.CTkButton(
            hdr, text="+ New Session",
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_H,
            text_color="white", corner_radius=6, height=32, width=130,
            command=self._on_new,
        ).pack(side="right", padx=24)

        # ── Main content ───────────────────────────────────────────────────
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=40, pady=30)

        # Left: big hero text
        hero = ctk.CTkFrame(content, fg_color="transparent", width=320)
        hero.pack(side="left", fill="y", padx=(0, 40))
        hero.pack_propagate(False)

        ctk.CTkLabel(
            hero, text="Welcome back.",
            font=ctk.CTkFont("Segoe UI", 28, "bold"),
            text_color=COLOR_TEXT, anchor="w",
        ).pack(anchor="w", pady=(20, 8))

        ctk.CTkLabel(
            hero,
            text="Select a previous session to review\nor start a new grading run.",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=COLOR_DIM, anchor="w", justify="left",
        ).pack(anchor="w", pady=(0, 24))

        ctk.CTkButton(
            hero, text="▶  Start New Grading Session",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_H,
            text_color="white", corner_radius=8, height=42,
            command=self._on_new,
        ).pack(fill="x", pady=(0, 12))

        # Divider
        sep = ctk.CTkFrame(content, fg_color=COLOR_BORDER, width=1)
        sep.pack(side="left", fill="y", padx=(0, 40))

        # Right: history list
        right = ctk.CTkFrame(content, fg_color="transparent")
        right.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(
            right, text="Previous Sessions",
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            text_color=COLOR_TEXT, anchor="w",
        ).pack(anchor="w", pady=(4, 12))

        self._list_frame = ctk.CTkScrollableFrame(
            right, fg_color=COLOR_PANEL,
            corner_radius=8, border_width=1, border_color=COLOR_BORDER,
        )
        self._list_frame.pack(fill="both", expand=True)

        self._load_history()

    # ──────────────────────────────────────────────────────────────────────────
    def _load_history(self):
        for w in self._list_frame.winfo_children():
            w.destroy()

        sessions = history.load()
        if not sessions:
            ctk.CTkLabel(
                self._list_frame,
                text="No previous sessions yet.\nRun the grader to see history here.",
                font=ctk.CTkFont("Segoe UI", 12),
                text_color=COLOR_DIM, justify="center",
            ).pack(expand=True, pady=40)
            return

        # Column header row
        hdr = ctk.CTkFrame(self._list_frame, fg_color=COLOR_CARD, corner_radius=4)
        hdr.pack(fill="x", pady=(0, 4), padx=2)
        for text, width in [("Date", 130), ("Folder", 260), ("Total", 55),
                             ("Compiled", 70), ("Avg Score", 80)]:
            ctk.CTkLabel(hdr, text=text, width=width,
                         font=ctk.CTkFont("Segoe UI", 10, "bold"),
                         text_color=COLOR_DIM, anchor="w",
                         ).pack(side="left", padx=8, pady=6)

        for i, s in enumerate(sessions):
            self._add_session_row(s, i)

    def _add_session_row(self, s: dict, idx: int):
        bg = COLOR_PANEL if idx % 2 == 0 else COLOR_CARD
        row = ctk.CTkFrame(self._list_frame, fg_color=bg,
                           corner_radius=4, cursor="hand2")
        row.pack(fill="x", pady=1, padx=2)

        avg_col = (COLOR_SUCCESS if s.get("avg", 0) >= 70
                   else COLOR_WARNING if s.get("avg", 0) >= 40
                   else COLOR_ERROR)

        folder_short = Path(s.get("folder", "")).name or s.get("folder", "—")

        cells = [
            (s.get("date", "—"),              130, COLOR_DIM),
            (folder_short,                    260, COLOR_TEXT),
            (str(s.get("total", 0)),           55, COLOR_TEXT),
            (str(s.get("compiled", 0)),         70, COLOR_SUCCESS),
            (f"{s.get('avg', 0):.1f}%",         80, avg_col),
        ]

        for text, width, color in cells:
            ctk.CTkLabel(row, text=text, width=width,
                         font=ctk.CTkFont("Segoe UI", 11),
                         text_color=color, anchor="w",
                         ).pack(side="left", padx=8, pady=8)

        # Open CSV button
        csv_path = s.get("csv", "")
        if csv_path and Path(csv_path).exists():
            ctk.CTkButton(
                row, text="Open CSV", width=80,
                font=ctk.CTkFont("Segoe UI", 10),
                fg_color="transparent", hover_color=COLOR_HIGHLIGHT,
                text_color=COLOR_DIM, border_color=COLOR_BORDER,
                border_width=1, corner_radius=4, height=26,
                command=lambda p=csv_path: os.startfile(p),
            ).pack(side="right", padx=8)

        # Load session
        folder = s.get("folder", "")
        def on_click(e, f=folder):
            if f:
                self._on_start(f)
        row.bind("<Button-1>", on_click)
        for child in row.winfo_children():
            child.bind("<Button-1>", on_click)

    def refresh(self):
        self._load_history()
