# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
main_window.py — Main application window with dashboard, grader, and history.
"""
import os
import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from typing import Optional

import customtkinter as ctk

from app.core.grader import GraderWorker, StudentResult, discover_files
from app.core import exporter
from app.core import plagiarism as plag_engine
from app.gui.plagiarism_panel import PlagiarismPanel
from app.gui.dashboard import Dashboard
from app.gui.detail_panel import DetailPanel
from app.gui.widgets import (
    GlassCard, SLabel, DangerBtn, SuccessBtn, OutlineBtn,
    StatusBadge, Divider,
)
from app.utils.config import (
    COLOR_BG, COLOR_PANEL, COLOR_CARD, COLOR_BORDER,
    COLOR_PRIMARY, COLOR_PRIMARY_H, COLOR_SUCCESS, COLOR_ERROR,
    COLOR_WARNING, COLOR_INFO, COLOR_TEXT, COLOR_DIM, COLOR_HIGHLIGHT,
    TAG_COLORS, DEFAULT_LOGIC_WEIGHT, DEFAULT_EXEC_WEIGHT,
    JDK_BIN, get_grade,
)
from app.utils import history
from app.utils.logger import logger
from app.utils.copyright import (
    COPYRIGHT_SHORT, COPYRIGHT_FULL, OWNER, VERSION, APP_NAME, GITHUB
)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# ═══════════════════════════════════════════════════════════════════════════════
class MainWindow(ctk.CTk):

    def __init__(self):
        super().__init__()
        self._results: list[StudentResult] = []
        self._stop_event   = threading.Event()
        self._selected_idx: Optional[int] = None
        self._row_frames:   list = []
        self._csv_path:     str  = ""
        self._total_files:  int  = 0

        # Thread-safe queue for UI updates — fixes "not responding"
        self._result_queue: queue.Queue = queue.Queue()

        self._setup_window()
        self._build_ui()
        self._start_pumps()
        self._show_dashboard()

    # ── Window ───────────────────────────────────────────────────────────────
    def _setup_window(self):
        self.title(f"OOP Grader  —  © 2026 Swarup GL")
        self.geometry("1400x860")
        self.minsize(1000, 640)
        self.resizable(True, True)          # resize / maximise / minimise ✓
        self.configure(fg_color=COLOR_BG)
        # Intercept the X button so we exit with code 0 (not tkinter's default 1)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_close(self):
        """Called when user clicks the window X button."""
        import os as _os
        self.destroy()
        _os._exit(0)   # force clean exit code 0 on Windows

    # ── Build all frames ─────────────────────────────────────────────────────
    def _build_ui(self):
        # Title bar (always visible)
        self._build_titlebar()

        # Container for swappable views
        self._view_container = ctk.CTkFrame(self, fg_color="transparent")
        self._view_container.pack(fill="both", expand=True)

        # Dashboard view
        self._dashboard = Dashboard(
            self._view_container,
            on_start=self._load_session_folder,
            on_new=self._show_grader,
        )

        # Grader view
        self._grader_frame = ctk.CTkFrame(
            self._view_container, fg_color="transparent", corner_radius=0
        )
        self._build_grader(self._grader_frame)

    # ── Title bar ─────────────────────────────────────────────────────────────
    def _build_titlebar(self):
        bar = ctk.CTkFrame(self, fg_color=COLOR_PANEL, height=48, corner_radius=0)
        bar.pack(fill="x", side="top")
        bar.pack_propagate(False)

        inner = ctk.CTkFrame(bar, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20)

        ctk.CTkLabel(
            inner, text="OOP Grader",
            font=ctk.CTkFont("Segoe UI", 15, "bold"),
            text_color=COLOR_TEXT,
        ).pack(side="left", pady=10)

        ctk.CTkLabel(
            inner, text="Hospital Patient Billing  —  Logic + Execution Scoring",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=COLOR_DIM,
        ).pack(side="left", padx=14)

        # Copyright label (always visible, right side)
        ctk.CTkLabel(
            inner, text=f"© 2026 Swarup GL",
            font=ctk.CTkFont("Segoe UI", 9),
            text_color=COLOR_DIM,
        ).pack(side="right", padx=(6, 0))

        # About button
        ctk.CTkButton(
            inner, text="About",
            font=ctk.CTkFont("Segoe UI", 10),
            fg_color="transparent", hover_color=COLOR_HIGHLIGHT,
            text_color=COLOR_DIM, border_color=COLOR_BORDER,
            border_width=1, corner_radius=4, height=24, width=52,
            command=self._show_about,
        ).pack(side="right", padx=4)

        # Nav buttons
        self._btn_nav_dash = ctk.CTkButton(
            inner, text="Dashboard",
            font=ctk.CTkFont("Segoe UI", 11),
            fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_H,
            text_color="white", corner_radius=4, height=28, width=90,
            command=self._show_dashboard,
        )
        self._btn_nav_dash.pack(side="right", padx=(8, 8))

        self._btn_nav_grader = ctk.CTkButton(
            inner, text="Grader",
            font=ctk.CTkFont("Segoe UI", 11),
            fg_color=COLOR_HIGHLIGHT, hover_color=COLOR_BORDER,
            text_color=COLOR_DIM, corner_radius=4, height=28, width=70,
            command=self._show_grader,
        )
        self._btn_nav_grader.pack(side="right")

        self._global_status = StatusBadge(inner)
        self._global_status.pack(side="right", padx=(0, 20))

    # ── View navigation ───────────────────────────────────────────────────────
    def _show_dashboard(self):
        self._dashboard.refresh()
        self._grader_frame.pack_forget()
        self._dashboard.pack(fill="both", expand=True)
        self._btn_nav_dash.configure(fg_color=COLOR_PRIMARY, text_color="white")
        self._btn_nav_grader.configure(fg_color=COLOR_HIGHLIGHT, text_color=COLOR_DIM)

    def _show_grader(self):
        self._dashboard.pack_forget()
        self._grader_frame.pack(fill="both", expand=True)
        self._btn_nav_grader.configure(fg_color=COLOR_PRIMARY, text_color="white")
        self._btn_nav_dash.configure(fg_color=COLOR_HIGHLIGHT, text_color=COLOR_DIM)

    def _show_about(self):
        """About / Copyright dialog — modal."""
        win = ctk.CTkToplevel(self)
        win.title("About OOP Grader")
        win.geometry("460x370")
        win.resizable(False, False)
        win.configure(fg_color=COLOR_PANEL)
        win.grab_set()
        win.lift()

        ctk.CTkLabel(
            win, text="🎓  OOP Grader",
            font=ctk.CTkFont("Segoe UI", 22, "bold"),
            text_color=COLOR_TEXT,
        ).pack(pady=(24, 4))

        ctk.CTkLabel(
            win, text=f"Version {VERSION}  —  Hospital Patient Billing Grader",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=COLOR_DIM,
        ).pack(pady=(0, 16))

        box = ctk.CTkFrame(win, fg_color=COLOR_CARD,
                           corner_radius=8, border_width=1,
                           border_color=COLOR_BORDER)
        box.pack(fill="both", expand=True, padx=28, pady=(0, 16))

        ctk.CTkLabel(
            box,
            text=(
                f"Copyright © 2026  {OWNER}\n"
                f"All Rights Reserved.\n\n"
                f"This software is the exclusive intellectual\n"
                f"property of {OWNER}.\n\n"
                f"Unauthorised copying, modification, redistribution\n"
                f"or commercial use of this application or its source\n"
                f"code is strictly prohibited without prior written\n"
                f"permission from the author.\n\n"
                f"GitHub: {GITHUB}"
            ),
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=COLOR_TEXT,
            justify="center",
        ).pack(expand=True, pady=16, padx=20)

        ctk.CTkButton(
            win, text="Close",
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_H,
            text_color="white", corner_radius=6, height=32, width=100,
            command=win.destroy,
        ).pack(pady=(0, 18))

    def _load_session_folder(self, folder: str):
        """Called from dashboard when a previous session is clicked."""
        self._folder_entry.delete(0, "end")
        self._folder_entry.insert(0, folder)
        self._show_grader()

    # ── Grader view ───────────────────────────────────────────────────────────
    def _build_grader(self, parent):
        body = ctk.CTkFrame(parent, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=8, pady=8)

        self._build_sidebar(body)

        right = ctk.CTkFrame(body, fg_color="transparent")
        right.pack(side="left", fill="both", expand=True)

        self._build_right_paned(right)

    # ── Sidebar ───────────────────────────────────────────────────────────────
    def _build_sidebar(self, parent):
        sidebar = GlassCard(parent, width=290)
        sidebar.pack(side="left", fill="y", padx=(0, 8))
        sidebar.pack_propagate(False)

        # Folder picker
        SLabel(sidebar, "Student Folder").pack(anchor="w", padx=14, pady=(12, 2))
        fr = ctk.CTkFrame(sidebar, fg_color="transparent")
        fr.pack(fill="x", padx=14, pady=(0, 8))
        self._folder_entry = ctk.CTkEntry(
            fr, placeholder_text="Select folder…",
            font=ctk.CTkFont("Consolas", 10),
            fg_color=COLOR_CARD, border_color=COLOR_BORDER,
            text_color=COLOR_TEXT, height=30,
        )
        self._folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        OutlineBtn(fr, "Browse", command=self._browse_folder, width=68).pack(side="right")

        # Action buttons
        bf = ctk.CTkFrame(sidebar, fg_color="transparent")
        bf.pack(fill="x", padx=14, pady=(0, 6))

        self._btn_run = SuccessBtn(bf, "Run Grader", icon="▶", command=self._on_run)
        self._btn_run.pack(fill="x", pady=(0, 4))

        self._btn_cancel = DangerBtn(bf, "Cancel", icon="✕",
                                     command=self._on_cancel, state="disabled")
        self._btn_cancel.pack(fill="x", pady=(0, 4))

        r2 = ctk.CTkFrame(bf, fg_color="transparent")
        r2.pack(fill="x")
        OutlineBtn(r2, "Export CSV", command=self._on_export
                   ).pack(side="left", fill="x", expand=True, padx=(0, 4))
        OutlineBtn(r2, "Open CSV", command=self._on_open_csv
                   ).pack(side="left", fill="x", expand=True)

        # Plagiarism check button
        self._btn_plag = ctk.CTkButton(
            bf, text="Check Plagiarism",
            font=ctk.CTkFont("Segoe UI", 11),
            fg_color=COLOR_WARNING, hover_color="#C87000",
            text_color="black", corner_radius=6, height=32,
            command=self._run_plagiarism,
        )
        self._btn_plag.pack(fill="x", pady=(6, 0))

        Divider(sidebar).pack(fill="x", padx=14, pady=8)

        # JDK
        jr = ctk.CTkFrame(sidebar, fg_color="transparent")
        jr.pack(fill="x", padx=14, pady=(0, 4))
        SLabel(jr, "JDK").pack(side="left")
        if JDK_BIN:
            ctk.CTkLabel(jr, text=f"✓ {Path(JDK_BIN).parent.name}",
                         font=ctk.CTkFont("Segoe UI", 10),
                         text_color=COLOR_SUCCESS).pack(side="right")
        else:
            ctk.CTkLabel(jr, text="✗ Not found",
                         font=ctk.CTkFont("Segoe UI", 10),
                         text_color=COLOR_ERROR).pack(side="right")

        Divider(sidebar).pack(fill="x", padx=14, pady=8)

        # Score weights
        SLabel(sidebar, "Score Weights").pack(anchor="w", padx=14, pady=(0, 4))

        self._logic_w_var = tk.IntVar(value=DEFAULT_LOGIC_WEIGHT)
        self._exec_w_var  = tk.IntVar(value=DEFAULT_EXEC_WEIGHT)

        def _sync_logic(*_):
            v = self._logic_w_var.get()
            self._exec_w_var.set(100 - v)
            self._logic_w_lbl.configure(text=f"{v}%")
            self._exec_w_lbl.configure(text=f"{100-v}%")
            self._recompute_scores()

        def _sync_exec(*_):
            v = self._exec_w_var.get()
            self._logic_w_var.set(100 - v)
            self._exec_w_lbl.configure(text=f"{v}%")
            self._logic_w_lbl.configure(text=f"{100-v}%")
            self._recompute_scores()

        for label, var, sync, attr in [
            ("Logic (OOP thinking)", self._logic_w_var, _sync_logic, "_logic_w_lbl"),
            ("Execution (output)",   self._exec_w_var,  _sync_exec,  "_exec_w_lbl"),
        ]:
            wr = ctk.CTkFrame(sidebar, fg_color="transparent")
            wr.pack(fill="x", padx=14, pady=(0, 1))
            ctk.CTkLabel(wr, text=label, font=ctk.CTkFont("Segoe UI", 10),
                         text_color=COLOR_DIM, anchor="w").pack(side="left")
            lbl = ctk.CTkLabel(wr, text=f"{var.get()}%",
                               font=ctk.CTkFont("Segoe UI", 10, "bold"),
                               text_color=COLOR_TEXT, width=32)
            lbl.pack(side="right")
            setattr(self, attr, lbl)
            ctk.CTkSlider(
                sidebar, from_=0, to=100, number_of_steps=20,
                variable=var, command=sync,
                progress_color=COLOR_PRIMARY, button_color=COLOR_PRIMARY, height=14,
            ).pack(fill="x", padx=14, pady=(0, 6))
            var.trace_add("write", sync)

        Divider(sidebar).pack(fill="x", padx=14, pady=8)

        # Stats
        SLabel(sidebar, "Session Stats").pack(anchor="w", padx=14, pady=(0, 4))
        self._stat_labels = {}
        for key, title in [("total", "Total graded"), ("compiled", "Compiled OK"),
                            ("a_grade", "Grade A / A+"), ("avg", "Average score")]:
            sr = ctk.CTkFrame(sidebar, fg_color="transparent")
            sr.pack(fill="x", padx=14, pady=1)
            ctk.CTkLabel(sr, text=title, font=ctk.CTkFont("Segoe UI", 10),
                         text_color=COLOR_DIM, anchor="w").pack(side="left")
            lbl = ctk.CTkLabel(sr, text="0", font=ctk.CTkFont("Segoe UI", 10, "bold"),
                               text_color=COLOR_TEXT)
            lbl.pack(side="right")
            self._stat_labels[key] = lbl

        Divider(sidebar).pack(fill="x", padx=14, pady=8)

        # Progress
        pr = ctk.CTkFrame(sidebar, fg_color="transparent")
        pr.pack(fill="x", padx=14, pady=(0, 4))
        SLabel(pr, "Progress").pack(side="left")
        self._progress_lbl = ctk.CTkLabel(pr, text="0 / 0",
                                          font=ctk.CTkFont("Segoe UI", 10),
                                          text_color=COLOR_DIM)
        self._progress_lbl.pack(side="right")
        self._progress_bar = ctk.CTkProgressBar(
            sidebar, height=8, corner_radius=4,
            fg_color=COLOR_BORDER, progress_color=COLOR_PRIMARY,
        )
        self._progress_bar.set(0)
        self._progress_bar.pack(fill="x", padx=14, pady=(0, 12))

    # ── Right paned window (resizable split) ──────────────────────────────────
    def _build_right_paned(self, parent):
        """Use tk.PanedWindow so the user can drag the divider between
        the results table and the detail panel."""
        pane = tk.PanedWindow(
            parent,
            orient=tk.VERTICAL,
            bg=COLOR_BORDER,
            sashwidth=5,
            sashrelief="flat",
            handlesize=0,
        )
        pane.pack(fill="both", expand=True)

        # Top pane: results table + console tabs
        top_card = ctk.CTkFrame(pane, fg_color=COLOR_PANEL,
                                corner_radius=8, border_width=1,
                                border_color=COLOR_BORDER)
        pane.add(top_card, minsize=200, stretch="always")
        self._build_results_area(top_card)

        # Bottom pane: detail panel
        bot_card = ctk.CTkFrame(pane, fg_color=COLOR_PANEL,
                                corner_radius=8, border_width=1,
                                border_color=COLOR_BORDER)
        pane.add(bot_card, minsize=160, stretch="never")
        self._detail_panel = DetailPanel(bot_card)
        self._detail_panel.pack(fill="both", expand=True)

        # Set initial sash position after window draws
        self.after(200, lambda: pane.sash_place(0, 0, 480))

    # ── Results area (tabs: Results | Console | Plagiarism) ──────────────────
    def _build_results_area(self, parent):
        hdr = ctk.CTkFrame(parent, fg_color="transparent")
        hdr.pack(fill="x", padx=12, pady=(10, 0))

        self._tab_results_btn = ctk.CTkButton(
            hdr, text="Results",
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_H,
            text_color="white", corner_radius=4, height=26, width=80,
            command=lambda: self._switch_tab("results"),
        )
        self._tab_results_btn.pack(side="left", padx=(0, 4))

        self._tab_console_btn = ctk.CTkButton(
            hdr, text="Console",
            font=ctk.CTkFont("Segoe UI", 11),
            fg_color=COLOR_HIGHLIGHT, hover_color=COLOR_BORDER,
            text_color=COLOR_DIM, corner_radius=4, height=26, width=80,
            command=lambda: self._switch_tab("console"),
        )
        self._tab_console_btn.pack(side="left", padx=(0, 4))

        self._tab_plag_btn = ctk.CTkButton(
            hdr, text="Plagiarism",
            font=ctk.CTkFont("Segoe UI", 11),
            fg_color=COLOR_HIGHLIGHT, hover_color=COLOR_BORDER,
            text_color=COLOR_DIM, corner_radius=4, height=26, width=90,
            command=lambda: self._switch_tab("plagiarism"),
        )
        self._tab_plag_btn.pack(side="left")

        self._table_status = StatusBadge(hdr)
        self._table_status.pack(side="right")
        OutlineBtn(hdr, "Clear", command=self._clear_results, height=26
                   ).pack(side="right", padx=(0, 8))

        Divider(parent).pack(fill="x", padx=12, pady=(6, 0))

        self._tab_content = ctk.CTkFrame(parent, fg_color="transparent")
        self._tab_content.pack(fill="both", expand=True, padx=12, pady=(4, 8))

        self._build_results_table()
        self._build_console()
        self._build_plagiarism_tab()
        self._results_frame.pack(fill="both", expand=True)

    def _build_plagiarism_tab(self):
        self._plag_frame = ctk.CTkFrame(self._tab_content, fg_color="transparent")
        self._plag_panel = PlagiarismPanel(self._plag_frame)
        self._plag_panel.pack(fill="both", expand=True)

    def _build_results_table(self):
        self._results_frame = ctk.CTkFrame(self._tab_content, fg_color="transparent")

        self._col_defs = [
            ("#", 35), ("Roll No", 100), ("File", 190),
            ("Compiled", 72), ("Logic", 72), ("Exec", 65),
            ("Final", 65), ("Grade", 52),
            ("OPD", 45), ("InP", 45), ("Crit", 45),
            ("Status", 90),
        ]

        hdr_frame = ctk.CTkFrame(self._results_frame, fg_color=COLOR_CARD, corner_radius=4)
        hdr_frame.pack(fill="x", pady=(0, 2))
        for col, w in self._col_defs:
            ctk.CTkLabel(hdr_frame, text=col, width=w,
                         font=ctk.CTkFont("Segoe UI", 10, "bold"),
                         text_color=COLOR_DIM, anchor="w",
                         ).grid(row=0, column=self._col_defs.index((col, w)),
                                padx=4, pady=5, sticky="w")

        self._rows_scroll = ctk.CTkScrollableFrame(
            self._results_frame, fg_color="transparent", corner_radius=0,
        )
        self._rows_scroll.pack(fill="both", expand=True)

    def _build_console(self):
        self._console_frame = ctk.CTkFrame(self._tab_content, fg_color="transparent")
        self._console_text = tk.Text(
            self._console_frame,
            bg=COLOR_BG, fg=COLOR_TEXT,
            font=("Consolas", 10),
            wrap="word", state="disabled",
            relief="flat", bd=0, padx=10, pady=8,
            selectbackground=COLOR_BORDER,
        )
        vsb = ctk.CTkScrollbar(self._console_frame, command=self._console_text.yview)
        self._console_text.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self._console_text.pack(side="left", fill="both", expand=True)
        for tag, color in TAG_COLORS.items():
            extra = {"font": ("Consolas", 10, "bold")} if tag == "HEADER" else {}
            self._console_text.tag_configure(tag, foreground=color, **extra)

    # ── Tab switching ─────────────────────────────────────────────────────────
    def _all_tab_btns(self):
        return [
            (self._tab_results_btn,  "results"),
            (self._tab_console_btn,  "console"),
            (self._tab_plag_btn,     "plagiarism"),
        ]

    def _switch_tab(self, tab: str):
        # Reset all buttons to inactive
        for btn, _ in self._all_tab_btns():
            btn.configure(fg_color=COLOR_HIGHLIGHT, text_color=COLOR_DIM)
        # Hide all frames
        for frame in (self._results_frame, self._console_frame, self._plag_frame):
            frame.pack_forget()
        # Activate selected
        if tab == "results":
            self._tab_results_btn.configure(fg_color=COLOR_PRIMARY, text_color="white")
            self._results_frame.pack(fill="both", expand=True)
        elif tab == "console":
            self._tab_console_btn.configure(fg_color=COLOR_PRIMARY, text_color="white")
            self._console_frame.pack(fill="both", expand=True)
        elif tab == "plagiarism":
            self._tab_plag_btn.configure(fg_color=COLOR_PRIMARY, text_color="white")
            self._plag_frame.pack(fill="both", expand=True)

    # ── Background pumps ──────────────────────────────────────────────────────
    def _start_pumps(self):
        # Log pump: flush logger to console widget
        self._pump_logs()
        # Result queue pump: drain grader results into table (fixes not responding)
        self._pump_results()

    def _pump_logs(self):
        """Flush pending log lines to console. 150ms interval."""
        if hasattr(self, "_console_text"):
            logger.flush(self._console_text, TAG_COLORS)
        self.after(150, self._pump_logs)

    def _pump_results(self):
        """
        Drain at most 8 results per tick from the queue.
        This prevents the main thread from freezing when 100 rows arrive at once.
        """
        processed = 0
        while processed < 8:
            try:
                sr = self._result_queue.get_nowait()
            except queue.Empty:
                break
            self._add_result_row(sr)
            self._update_stats()
            done = len(self._results)
            total = self._total_files or done
            frac = done / total if total else 0
            self._progress_bar.set(frac)
            self._progress_lbl.configure(text=f"{done} / {total}")
            processed += 1
        self.after(120, self._pump_results)

    # ── Welcome / console init ────────────────────────────────────────────────
    def _print_welcome(self):
        logger.header("=" * 55)
        logger.header("  OOP Grader — ready")
        logger.header("=" * 55)
        logger.info("  Select folder and click ▶ Run Grader")
        if JDK_BIN:
            logger.success(f"  JDK: {JDK_BIN}")
        else:
            logger.error("  JDK not found — execution scoring disabled")
        logger.header("-" * 55)

    # ── Row rendering ─────────────────────────────────────────────────────────
    def _add_result_row(self, sr: StudentResult):
        idx  = len(self._row_frames)
        even = idx % 2 == 0

        STATUS_COLORS = {"success": COLOR_SUCCESS, "partial": COLOR_INFO,
                         "warning": COLOR_WARNING,  "error":   COLOR_ERROR}
        STATUS_TEXT   = {"success": "Good", "partial": "Partial",
                         "warning": "Weak", "error":   "Failed"}

        sc = STATUS_COLORS.get(sr.status_tag, COLOR_DIM)
        sl = STATUS_TEXT.get(sr.status_tag, "—")

        comp_col  = COLOR_SUCCESS if (sr.execution and sr.execution.compiled) else COLOR_DIM
        logic_col = COLOR_SUCCESS if sr.logic_score >= 70 else COLOR_WARNING if sr.logic_score >= 40 else COLOR_ERROR
        exec_col  = COLOR_SUCCESS if sr.exec_score  >= 70 else COLOR_WARNING if sr.exec_score  >= 40 else COLOR_ERROR
        final_col = COLOR_SUCCESS if sr.final_score >= 70 else COLOR_WARNING if sr.final_score >= 40 else COLOR_ERROR

        row = ctk.CTkFrame(
            self._rows_scroll,
            fg_color=COLOR_PANEL if even else COLOR_CARD,
            corner_radius=3, cursor="hand2",
        )
        row.pack(fill="x", pady=1)

        def _chk(cond): return "✔" if cond else "·"
        ex = sr.execution

        cells = [
            (str(sr.index),                           35,  COLOR_DIM),
            (sr.roll_no,                             100,  COLOR_TEXT),
            (sr.java_file.name[:24],                 190,  COLOR_DIM),
            ("Yes" if ex and ex.compiled else "No",   72,  comp_col),
            (f"{sr.logic_score:.0f}",                 72,  logic_col),
            (f"{sr.exec_score:.0f}",                  65,  exec_col),
            (f"{sr.final_score:.1f}",                 65,  final_col),
            (sr.grade,                                52,  final_col),
            (_chk(ex and ex.opd_pass),                45,  COLOR_SUCCESS if ex and ex.opd_pass  else COLOR_DIM),
            (_chk(ex and ex.inp_pass),                45,  COLOR_SUCCESS if ex and ex.inp_pass  else COLOR_DIM),
            (_chk(ex and ex.crit_pass),               45,  COLOR_SUCCESS if ex and ex.crit_pass else COLOR_DIM),
            (sl,                                      90,  sc),
        ]

        for col_i, (text, width, color) in enumerate(cells):
            ctk.CTkLabel(
                row, text=text, width=width,
                font=ctk.CTkFont("Consolas" if col_i in (4, 5, 6) else "Segoe UI", 10,
                                  "bold" if col_i in (6, 7) else "normal"),
                text_color=color, anchor="w",
            ).grid(row=0, column=col_i, padx=3, pady=5, sticky="w")

        def on_click(e, sr=sr, row=row, idx=idx):
            self._select_row(idx, row, sr)

        row.bind("<Button-1>", on_click)
        for child in row.winfo_children():
            child.bind("<Button-1>", on_click)

        self._row_frames.append((row, sr))

    def _select_row(self, idx, row, sr):
        if self._selected_idx is not None and self._selected_idx < len(self._row_frames):
            prev_row, _ = self._row_frames[self._selected_idx]
            prev_row.configure(
                fg_color=COLOR_PANEL if self._selected_idx % 2 == 0 else COLOR_CARD
            )
        self._selected_idx = idx
        row.configure(fg_color=COLOR_HIGHLIGHT)
        self._detail_panel.load_student(sr)

    # ── Stats ─────────────────────────────────────────────────────────────────
    def _update_stats(self):
        if not self._results:
            return
        total    = len(self._results)
        compiled = sum(1 for r in self._results if r.execution and r.execution.compiled)
        a_grade  = sum(1 for r in self._results if r.grade in ("A+", "A"))
        avg      = sum(r.final_score for r in self._results) / total
        self._stat_labels["total"].configure(text=str(total))
        self._stat_labels["compiled"].configure(text=str(compiled))
        self._stat_labels["a_grade"].configure(text=str(a_grade))
        self._stat_labels["avg"].configure(
            text=f"{avg:.1f}%",
            text_color=(COLOR_SUCCESS if avg >= 70 else COLOR_WARNING if avg >= 40 else COLOR_ERROR)
        )

    # ── Recompute on slider change ────────────────────────────────────────────
    def _recompute_scores(self):
        if not self._results:
            return
        lw, ew = self._logic_w_var.get(), self._exec_w_var.get()
        for sr in self._results:
            sr.compute_final(lw, ew)
        for rf, _ in self._row_frames:
            rf.destroy()
        self._row_frames.clear()
        self._selected_idx = None
        for sr in self._results:
            self._add_result_row(sr)
        self._update_stats()

    # ── Button actions ────────────────────────────────────────────────────────
    def _browse_folder(self):
        path = filedialog.askdirectory(title="Select Student Java Files Folder")
        if path:
            self._folder_entry.delete(0, "end")
            self._folder_entry.insert(0, path)

    def _on_run(self):
        folder_str = self._folder_entry.get().strip()
        if not folder_str:
            messagebox.showerror("No Folder", "Please select a folder first.")
            return
        folder = Path(folder_str)
        if not folder.is_dir():
            messagebox.showerror("Invalid Folder", f"'{folder}' is not a valid directory.")
            return

        # Reset UI
        for rf, _ in self._row_frames:
            rf.destroy()
        self._row_frames.clear()
        self._results.clear()
        self._selected_idx = None
        self._detail_panel.clear()
        self._progress_bar.set(0)
        while not self._result_queue.empty():
            self._result_queue.get_nowait()

        self._btn_run.configure(state="disabled")
        self._btn_cancel.configure(state="normal")
        self._global_status.set("running", "Grading")
        self._table_status.set("running", "Running")
        self._switch_tab("results")
        self._show_grader()

        files = discover_files(folder)
        self._total_files = len(files)

        lw = self._logic_w_var.get()
        ew = self._exec_w_var.get()
        stop = threading.Event()
        self._stop_event = stop

        def _on_result(sr: StudentResult):
            # ← runs in grader thread, only touches the queue (thread-safe)
            self._results.append(sr)
            self._result_queue.put(sr)

        def _on_finish(results):
            self.after(0, self._finish_grading, results, folder)

        worker = GraderWorker(
            folder=folder,
            logic_weight=float(lw),
            exec_weight=float(ew),
            on_result=_on_result,
            on_finish=_on_finish,
            stop_event=stop,
        )
        threading.Thread(target=worker.run, daemon=True).start()
        self._print_welcome()

    def _finish_grading(self, results, folder):
        self._btn_run.configure(state="normal")
        self._btn_cancel.configure(state="disabled")
        self._global_status.set("done", "Done")
        self._table_status.set("done", f"{len(results)} graded")
        self._progress_bar.set(1.0)
        self._update_stats()

        if results:
            try:
                self._csv_path = exporter.write(results, folder)
                expected = str(folder / "oop_results.csv")
                if self._csv_path != expected:
                    # Saved to fallback — notify user
                    logger.warning(
                        f"oop_results.csv was open/locked — saved to:\n  {self._csv_path}"
                    )
                    from tkinter import messagebox
                    messagebox.showwarning(
                        "File was locked",
                        f"oop_results.csv was open in another program.\n\n"
                        f"Results saved to:\n{self._csv_path}"
                    )
                else:
                    logger.success(f"Saved: {self._csv_path}")
            except Exception as e:
                logger.error(f"Could not save CSV: {e}")

            # Save session to history
            total    = len(results)
            compiled = sum(1 for r in results if r.execution and r.execution.compiled)
            avg      = sum(r.final_score for r in results) / total
            history.save_session(str(folder), total, compiled, avg, self._csv_path)


    def _run_plagiarism(self):
        """Run pairwise similarity check — fully non-blocking."""
        folder_str = self._folder_entry.get().strip()
        if not folder_str:
            messagebox.showerror("No Folder", "Select a student folder first.")
            return
        folder = Path(folder_str)
        if not folder.is_dir():
            messagebox.showerror("Invalid Folder", "Folder not found.")
            return

        files = list(folder.rglob("*.java"))
        if len(files) < 2:
            messagebox.showinfo("Not enough files",
                                "Need at least 2 .java files to compare.")
            return

        roll_map: dict[str, str] = {}
        for sr in self._results:
            roll_map[sr.java_file.name] = sr.roll_no

        total_pairs = len(files) * (len(files) - 1) // 2
        self._btn_plag.configure(state="disabled", text="Checking…")
        self._global_status.set("running", "Plagiarism")
        self._switch_tab("plagiarism")
        self._plag_panel.show_progress(0, total_pairs)
        logger.info(f"Plagiarism: {len(files)} files → {total_pairs} pairs…")

        # Progress updates via a queue (thread-safe)
        prog_q: queue.Queue = queue.Queue()
        stop = self._stop_event

        def _on_prog(done, total):
            prog_q.put((done, total))

        def _worker():
            result = plag_engine.run_check(
                files=files,
                roll_map=roll_map,
                threshold=0.30,
                on_progress=_on_prog,
                stop_event=stop,
            )
            self.after(0, self._finish_plagiarism, result)

        threading.Thread(target=_worker, daemon=True).start()

        # Drain progress queue on the main thread every 200ms
        def _drain_progress():
            latest = None
            while True:
                try:
                    latest = prog_q.get_nowait()
                except queue.Empty:
                    break
            if latest:
                self._plag_panel.show_progress(*latest)
            # Keep polling until button is re-enabled
            if self._btn_plag.cget("state") == "disabled":
                self.after(200, _drain_progress)

        self.after(200, _drain_progress)

    def _finish_plagiarism(self, result):
        self._btn_plag.configure(state="normal", text="Check Plagiarism")
        self._global_status.set("done", "Done")
        self._plag_panel.load_result(result)
        logger.success(
            f"Done: {result.total} pairs, "
            f"{result.high} high-risk, {result.medium} medium-risk."
        )


    def _on_cancel(self):
        self._stop_event.set()
        self._global_status.set("warning", "Stopping")

    def _on_export(self):
        if not self._results:
            messagebox.showinfo("No Data", "Run the grader first.")
            return
        folder = Path(self._folder_entry.get().strip())
        path = exporter.write(self._results, folder)
        self._csv_path = path
        logger.success(f"Exported → {path}")
        messagebox.showinfo("Exported", f"Saved to:\n{path}")

    def _on_open_csv(self):
        if self._csv_path and Path(self._csv_path).is_file():
            os.startfile(self._csv_path)
        else:
            messagebox.showinfo("No CSV", "Export first or run the grader.")

    def _clear_results(self):
        for rf, _ in self._row_frames:
            rf.destroy()
        self._row_frames.clear()
        self._results.clear()
        self._selected_idx = None
        self._detail_panel.clear()
        self._progress_bar.set(0)
        self._progress_lbl.configure(text="0 / 0")
        for lbl in self._stat_labels.values():
            lbl.configure(text="0")
        self._global_status.set("idle")
        self._table_status.set("idle")
