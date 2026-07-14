# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
detail_panel.py — Shows source code and scoring breakdown for a selected student.
"""
import tkinter as tk
import customtkinter as ctk
from app.gui.widgets import GlassCard, SLabel, Divider, ScoreRing
from app.utils.config import (
    COLOR_BG, COLOR_PANEL, COLOR_CARD, COLOR_BORDER, COLOR_TEXT, COLOR_DIM,
    COLOR_PRIMARY, COLOR_PRIMARY_H, COLOR_SUCCESS, COLOR_ERROR, COLOR_WARNING, COLOR_INFO,
    COLOR_HIGHLIGHT, get_grade,
)


# ── Keyword colors for basic Java syntax highlighting ──────────────────────
JAVA_KEYWORDS = [
    "class", "extends", "implements", "interface", "abstract",
    "public", "private", "protected", "static", "void", "int",
    "double", "float", "long", "boolean", "String", "char", "byte",
    "short", "new", "return", "if", "else", "for", "while", "do",
    "switch", "case", "break", "continue", "this", "super",
    "import", "package", "null", "true", "false", "final",
    "override", "throws", "throw", "try", "catch", "finally",
]


class DetailPanel(ctk.CTkFrame):
    """
    Shows detailed scoring breakdown + source code for a selected student.
    Has two tab-like views: Code | Score Breakdown.
    """

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=COLOR_PANEL, corner_radius=0, **kw)
        self._current_tab = "breakdown"
        self._build()

    def _build(self):
        # ── Header row ───────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=16, pady=(10, 0))

        self._name_label = ctk.CTkLabel(
            hdr, text="Select a student from the table above",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=COLOR_PRIMARY, anchor="w",
        )
        self._name_label.pack(side="left")

        # Tab buttons
        tab_frame = ctk.CTkFrame(hdr, fg_color="transparent")
        tab_frame.pack(side="right")

        self._tab_breakdown = ctk.CTkButton(
            tab_frame, text="Score Breakdown",
            font=ctk.CTkFont("Segoe UI", 11),
            fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_H,
            text_color="white", corner_radius=4, height=26,
            command=lambda: self._switch_tab("breakdown"),
        )
        self._tab_breakdown.pack(side="left", padx=(0, 4))

        self._tab_code = ctk.CTkButton(
            tab_frame, text="Source Code",
            font=ctk.CTkFont("Segoe UI", 11),
            fg_color=COLOR_HIGHLIGHT, hover_color=COLOR_BORDER,
            text_color=COLOR_DIM, corner_radius=4, height=26,
            command=lambda: self._switch_tab("code"),
        )
        self._tab_code.pack(side="left")

        Divider(self).pack(fill="x", padx=16, pady=(8, 0))

        # ── Score summary bar ────────────────────────────────────────
        score_bar = ctk.CTkFrame(self, fg_color="transparent")
        score_bar.pack(fill="x", padx=16, pady=6)

        self._ring_logic = ScoreRing(score_bar, "Logic /100", COLOR_TEXT)
        self._ring_logic.pack(side="left", expand=True, fill="both", padx=(0, 4))

        self._ring_exec = ScoreRing(score_bar, "Execution /100", COLOR_TEXT)
        self._ring_exec.pack(side="left", expand=True, fill="both", padx=(0, 4))

        self._ring_final = ScoreRing(score_bar, "Final Score", COLOR_PRIMARY)
        self._ring_final.pack(side="left", expand=True, fill="both", padx=(0, 4))

        self._ring_grade = ScoreRing(score_bar, "Grade", COLOR_TEXT)
        self._ring_grade.pack(side="left", expand=True, fill="both")

        Divider(self).pack(fill="x", padx=16, pady=(4, 0))

        # ── Content area (swapped by tabs) ───────────────────────────
        self._content = ctk.CTkFrame(self, fg_color="transparent")
        self._content.pack(fill="both", expand=True, padx=16, pady=(6, 12))

        self._build_breakdown_view()
        self._build_code_view()

        # Default: breakdown
        self._breakdown_frame.pack(fill="both", expand=True)
        self._code_frame.pack_forget()

    def _build_breakdown_view(self):
        self._breakdown_frame = ctk.CTkFrame(self._content, fg_color="transparent")

        # Category headers + criteria list
        self._breakdown_scroll = ctk.CTkScrollableFrame(
            self._breakdown_frame,
            fg_color=COLOR_BG,
            corner_radius=6,
            border_width=1, border_color=COLOR_BORDER,
        )
        self._breakdown_scroll.pack(fill="both", expand=True)

        # Placeholder
        self._bd_placeholder = ctk.CTkLabel(
            self._breakdown_scroll,
            text="Click a student row to see their detailed score breakdown here.\n\nEach criterion shows:\n  ✅ points awarded  →  reason\n  ❌ points missed  →  what went wrong",
            font=ctk.CTkFont("Segoe UI", 12),
            text_color=COLOR_DIM,
            justify="center",
        )
        self._bd_placeholder.pack(expand=True, pady=40)

    def _build_code_view(self):
        self._code_frame = ctk.CTkFrame(self._content, fg_color="transparent")

        self._code_text = tk.Text(
            self._code_frame,
            bg=COLOR_BG, fg=COLOR_TEXT,
            font=("Consolas", 11),
            wrap="none", state="disabled",
            relief="flat", bd=0,
            selectbackground=COLOR_BORDER,
            padx=12, pady=8,
        )
        vsb = ctk.CTkScrollbar(self._code_frame, command=self._code_text.yview)
        hsb = ctk.CTkScrollbar(self._code_frame, command=self._code_text.xview,
                                orientation="horizontal")
        self._code_text.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side="right",  fill="y")
        hsb.pack(side="bottom", fill="x")
        self._code_text.pack(side="left", fill="both", expand=True)

        # VS Code-style syntax highlight colors
        self._code_text.tag_configure("keyword",    foreground="#569CD6")  # blue
        self._code_text.tag_configure("string",     foreground="#CE9178")  # orange-tan
        self._code_text.tag_configure("comment",    foreground="#6A9955", font=("Consolas", 11, "italic"))  # green
        self._code_text.tag_configure("number",     foreground="#B5CEA8")  # light green
        self._code_text.tag_configure("class_name", foreground="#4EC9B0")  # teal
        self._code_text.tag_configure("annotation", foreground="#DCDCAA")  # yellow

    # ── Tab switching ─────────────────────────────────────────────────────
    def _switch_tab(self, tab: str):
        self._current_tab = tab
        if tab == "breakdown":
            self._tab_breakdown.configure(fg_color=COLOR_PRIMARY, text_color="white")
            self._tab_code.configure(fg_color=COLOR_HIGHLIGHT, text_color=COLOR_DIM)
            self._code_frame.pack_forget()
            self._breakdown_frame.pack(fill="both", expand=True)
        else:
            self._tab_code.configure(fg_color=COLOR_PRIMARY, text_color="white")
            self._tab_breakdown.configure(fg_color=COLOR_HIGHLIGHT, text_color=COLOR_DIM)
            self._breakdown_frame.pack_forget()
            self._code_frame.pack(fill="both", expand=True)

    # ── Public API ────────────────────────────────────────────────────────
    def load_student(self, sr):
        """Load a StudentResult into the detail panel."""
        from app.core.grader import StudentResult
        self._name_label.configure(
            text=f"📄  {sr.java_file.name}  —  {sr.roll_no}"
        )

        # Score rings
        lc = COLOR_SUCCESS if sr.logic_score >= 70 else COLOR_WARNING if sr.logic_score >= 40 else COLOR_ERROR
        ec = COLOR_SUCCESS if sr.exec_score  >= 70 else COLOR_WARNING if sr.exec_score  >= 40 else COLOR_ERROR
        fc = COLOR_SUCCESS if sr.final_score >= 70 else COLOR_WARNING if sr.final_score >= 40 else COLOR_ERROR
        gc = COLOR_SUCCESS if sr.grade in ("A+","A") else COLOR_WARNING if sr.grade in ("B","C") else COLOR_ERROR

        self._ring_logic.set(f"{sr.logic_score:.0f}", lc)
        self._ring_exec.set(f"{sr.exec_score:.0f}", ec)
        self._ring_final.set(f"{sr.final_score:.1f}", fc)
        self._ring_grade.set(sr.grade, gc)

        # Breakdown
        self._populate_breakdown(sr)
        # Code
        self._populate_code(sr.source_code)

    def _populate_breakdown(self, sr):
        # Clear
        for w in self._breakdown_scroll.winfo_children():
            w.destroy()

        if not sr.analysis:
            ctk.CTkLabel(self._breakdown_scroll,
                         text="No analysis available.",
                         text_color=COLOR_DIM).pack(pady=20)
            return

        current_cat = None
        for cr in sr.analysis.criteria:
            # Category header
            if cr.category != current_cat:
                current_cat = cr.category
                cat_pts = sum(
                    c.points_awarded for c in sr.analysis.criteria
                    if c.category == current_cat
                )
                cat_max = sum(
                    c.max_points for c in sr.analysis.criteria
                    if c.category == current_cat
                )

                cat_hdr = ctk.CTkFrame(
                    self._breakdown_scroll,
                    fg_color=COLOR_HIGHLIGHT, corner_radius=6,
                )
                cat_hdr.pack(fill="x", pady=(10, 4), padx=4)
                ctk.CTkLabel(
                    cat_hdr,
                    text=f"  {current_cat}",
                    font=ctk.CTkFont("Segoe UI", 11, "bold"),
                    text_color=COLOR_PRIMARY, anchor="w",
                ).pack(side="left", pady=5)
                ctk.CTkLabel(
                    cat_hdr,
                    text=f"{cat_pts:.0f}/{cat_max:.0f}  ",
                    font=ctk.CTkFont("Segoe UI", 11, "bold"),
                    text_color=COLOR_SUCCESS if cat_pts >= cat_max * 0.7 else COLOR_WARNING,
                    anchor="e",
                ).pack(side="right", pady=5)

            # Criterion row — same neutral background for all, only text color differs
            icon      = "+" if cr.passed else "-"
            desc_col  = COLOR_TEXT if cr.passed else COLOR_DIM
            pts_col   = COLOR_SUCCESS if cr.passed else COLOR_DIM

            row = ctk.CTkFrame(
                self._breakdown_scroll,
                fg_color=COLOR_CARD,
                corner_radius=4,
            )
            row.pack(fill="x", pady=1, padx=2)

            ctk.CTkLabel(
                row,
                text=f" {icon} {cr.points_awarded:.0f}/{cr.max_points:.0f}",
                font=ctk.CTkFont("Consolas", 11),
                text_color=pts_col, anchor="w", width=90,
            ).grid(row=0, column=0, pady=5, padx=(6, 0), sticky="w")

            ctk.CTkLabel(
                row,
                text=cr.description,
                font=ctk.CTkFont("Segoe UI", 11),
                text_color=desc_col, anchor="w",
            ).grid(row=0, column=1, pady=5, padx=8, sticky="w")

            ctk.CTkLabel(
                row,
                text=f"  {cr.reason}",
                font=ctk.CTkFont("Segoe UI", 10),
                text_color=COLOR_DIM, anchor="w", wraplength=520,
            ).grid(row=1, column=1, columnspan=2, pady=(0, 5), padx=8, sticky="w")

        # Execution section
        Divider(self._breakdown_scroll).pack(fill="x", padx=4, pady=8)

        ex_hdr = ctk.CTkFrame(self._breakdown_scroll,
                               fg_color=COLOR_CARD, corner_radius=4)
        ex_hdr.pack(fill="x", pady=(0, 2), padx=2)
        ctk.CTkLabel(ex_hdr, text="  Execution (Compile + Output)",
                     font=ctk.CTkFont("Segoe UI", 11, "bold"),
                     text_color=COLOR_PRIMARY, anchor="w").pack(side="left", pady=5)
        ctk.CTkLabel(ex_hdr,
                     text=f"{sr.exec_score:.0f}/100  ",
                     font=ctk.CTkFont("Segoe UI", 11),
                     text_color=COLOR_TEXT,
                     anchor="e").pack(side="right", pady=5)

        if sr.execution:
            for reason in sr.execution.reasons:
                tc = COLOR_SUCCESS if "✅" in reason else COLOR_ERROR
                r_row = ctk.CTkFrame(self._breakdown_scroll,
                                     fg_color=COLOR_CARD, corner_radius=4)
                r_row.pack(fill="x", pady=1, padx=2)
                ctk.CTkLabel(r_row, text=f"  {reason}",
                             font=ctk.CTkFont("Consolas", 10),
                             text_color=tc, anchor="w",
                             wraplength=560).pack(pady=4, padx=8, anchor="w")

    def _populate_code(self, source: str):
        import re
        self._code_text.configure(state="normal")
        self._code_text.delete("1.0", "end")
        self._code_text.insert("1.0", source)

        # Basic syntax highlighting
        content = source
        offset = "1.0"

        # Comments
        for m in re.finditer(r'//[^\n]*|/\*[\s\S]*?\*/', content):
            s, e = f"1.0+{m.start()}c", f"1.0+{m.end()}c"
            self._code_text.tag_add("comment", s, e)

        # Strings
        for m in re.finditer(r'"[^"\\]*(?:\\.[^"\\]*)*"', content):
            s, e = f"1.0+{m.start()}c", f"1.0+{m.end()}c"
            self._code_text.tag_add("string", s, e)

        # Annotations
        for m in re.finditer(r'@\w+', content):
            s, e = f"1.0+{m.start()}c", f"1.0+{m.end()}c"
            self._code_text.tag_add("annotation", s, e)

        # Numbers
        for m in re.finditer(r'\b\d+\.?\d*\b', content):
            s, e = f"1.0+{m.start()}c", f"1.0+{m.end()}c"
            self._code_text.tag_add("number", s, e)

        # Keywords
        for kw in JAVA_KEYWORDS:
            for m in re.finditer(rf'\b{kw}\b', content):
                s, e = f"1.0+{m.start()}c", f"1.0+{m.end()}c"
                self._code_text.tag_add("keyword", s, e)

        self._code_text.configure(state="disabled")

    def clear(self):
        self._name_label.configure(text="Select a student from the table above")
        self._ring_logic.set("—")
        self._ring_exec.set("—")
        self._ring_final.set("—")
        self._ring_grade.set("—")
        for w in self._breakdown_scroll.winfo_children():
            w.destroy()
        self._bd_placeholder = ctk.CTkLabel(
            self._breakdown_scroll,
            text="Click a student row to see their detailed score breakdown here.",
            font=ctk.CTkFont("Segoe UI", 12),
            text_color=COLOR_DIM,
        )
        self._bd_placeholder.pack(expand=True, pady=40)
        self._code_text.configure(state="normal")
        self._code_text.delete("1.0", "end")
        self._code_text.configure(state="disabled")
