# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
plagiarism_panel.py — UI panel that shows plagiarism check results.
Uses a tk.Text-based table (MUCH faster than individual CTk widgets).
"""
import tkinter as tk
import customtkinter as ctk

from app.gui.widgets import SLabel, Divider, OutlineBtn
from app.utils.config import (
    COLOR_BG, COLOR_PANEL, COLOR_CARD, COLOR_BORDER,
    COLOR_PRIMARY, COLOR_PRIMARY_H, COLOR_SUCCESS, COLOR_ERROR,
    COLOR_WARNING, COLOR_TEXT, COLOR_DIM, COLOR_HIGHLIGHT,
)

_MAX_ROWS = 300   # never render more than this many rows at once


class PlagiarismPanel(ctk.CTkFrame):
    """
    Shows a pairwise similarity table using a tk.Text canvas (fast).
    """

    def __init__(self, master, **kw):
        super().__init__(master, fg_color="transparent", **kw)
        self._all_pairs: list = []
        self._threshold = 0.30
        self._build()

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build(self):
        # ── Summary cards ─────────────────────────────────────────────────
        self._summary_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._summary_frame.pack(fill="x", padx=4, pady=(0, 6))
        self._stat_labels: dict[str, ctk.CTkLabel] = {}
        for key, title, color in [
            ("total",   "Pairs Checked",    COLOR_DIM),
            ("flagged", "Flagged",          COLOR_PRIMARY),
            ("high",    "High Risk  ≥80%",  COLOR_ERROR),
            ("medium",  "Medium  ≥60%",     COLOR_WARNING),
        ]:
            card = ctk.CTkFrame(self._summary_frame, fg_color=COLOR_PANEL,
                                corner_radius=6, border_width=1,
                                border_color=COLOR_BORDER)
            card.pack(side="left", expand=True, fill="both", padx=(0, 6))
            SLabel(card, title, color=COLOR_DIM).pack(pady=(6, 0))
            lbl = ctk.CTkLabel(card, text="—",
                               font=ctk.CTkFont("Segoe UI", 17, "bold"),
                               text_color=color)
            lbl.pack(pady=(2, 6))
            self._stat_labels[key] = lbl

        # ── Filter + legend row ────────────────────────────────────────────
        frow = ctk.CTkFrame(self, fg_color="transparent")
        frow.pack(fill="x", padx=4, pady=(0, 4))

        SLabel(frow, "Min similarity:").pack(side="left", padx=(0, 6))
        self._thresh_var = tk.IntVar(value=30)
        self._thresh_lbl = ctk.CTkLabel(frow, text="30%",
                                        font=ctk.CTkFont("Segoe UI", 11, "bold"),
                                        text_color=COLOR_TEXT, width=40)
        self._thresh_lbl.pack(side="left")
        ctk.CTkSlider(
            frow, from_=10, to=95, number_of_steps=17,
            variable=self._thresh_var, width=160,
            progress_color=COLOR_PRIMARY, button_color=COLOR_PRIMARY, height=14,
            command=self._on_threshold_change,
        ).pack(side="left", padx=6)

        self._count_lbl = ctk.CTkLabel(
            frow, text="", font=ctk.CTkFont("Segoe UI", 10), text_color=COLOR_DIM)
        self._count_lbl.pack(side="left", padx=10)

        # Progress bar (shown during check)
        self._prog_frame = ctk.CTkFrame(frow, fg_color="transparent")
        self._prog_bar = ctk.CTkProgressBar(
            self._prog_frame, width=160, height=10,
            fg_color=COLOR_BORDER, progress_color=COLOR_PRIMARY,
        )
        self._prog_bar.set(0)
        self._prog_lbl = ctk.CTkLabel(
            self._prog_frame, text="Checking…",
            font=ctk.CTkFont("Segoe UI", 10), text_color=COLOR_DIM)

        for text, col in [("● High ≥80%", COLOR_ERROR),
                           ("● Med ≥60%",  COLOR_WARNING),
                           ("● Low ≥30%",  COLOR_DIM)]:
            ctk.CTkLabel(frow, text=text, font=ctk.CTkFont("Segoe UI", 10),
                         text_color=col).pack(side="right", padx=4)

        Divider(self).pack(fill="x", padx=4, pady=(0, 4))

        # ── Fast text-based table ──────────────────────────────────────────
        tbl_frame = ctk.CTkFrame(self, fg_color=COLOR_PANEL,
                                 corner_radius=6, border_width=1,
                                 border_color=COLOR_BORDER)
        tbl_frame.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        # Column header (fixed tk.Label row)
        hdr = tk.Frame(tbl_frame, bg=COLOR_CARD)
        hdr.pack(fill="x")
        for text, w in [("#", 4), ("Roll A", 12), ("Roll B", 12),
                        ("File A", 22), ("File B", 22),
                        ("Similarity", 11), ("Risk", 9)]:
            tk.Label(hdr, text=text, width=w, anchor="w",
                     bg=COLOR_CARD, fg=COLOR_DIM,
                     font=("Segoe UI", 9, "bold"),
                     padx=6, pady=4).pack(side="left")

        # Scrollable text widget — ultra-fast for large result sets
        txt_container = ctk.CTkFrame(tbl_frame, fg_color="transparent")
        txt_container.pack(fill="both", expand=True)

        self._text = tk.Text(
            txt_container,
            bg=COLOR_PANEL, fg=COLOR_TEXT,
            font=("Consolas", 10),
            state="disabled", relief="flat", bd=0,
            wrap="none", cursor="arrow",
            padx=6, pady=2,
            selectbackground=COLOR_HIGHLIGHT,
        )
        vsb = ctk.CTkScrollbar(txt_container, command=self._text.yview)
        self._text.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self._text.pack(side="left", fill="both", expand=True)

        # Text tags for colouring
        self._text.tag_configure("high",   foreground=COLOR_ERROR)
        self._text.tag_configure("medium", foreground=COLOR_WARNING)
        self._text.tag_configure("low",    foreground=COLOR_DIM)
        self._text.tag_configure("name",   foreground=COLOR_TEXT)
        self._text.tag_configure("even",   background=COLOR_PANEL)
        self._text.tag_configure("odd",    background=COLOR_CARD)

        # Placeholder text
        self._show_placeholder()

    # ── Placeholder ───────────────────────────────────────────────────────────
    def _show_placeholder(self):
        self._write_text(
            "\n\n  Plagiarism check not run yet.\n\n"
            "  Grade students first, then click  'Check Plagiarism'  in the sidebar.\n",
            tag="low"
        )

    # ── Progress ──────────────────────────────────────────────────────────────
    def show_progress(self, done: int, total: int):
        """Called from main thread during computation to show progress."""
        if not self._prog_frame.winfo_ismapped():
            self._prog_frame.pack(side="left", padx=8)
            self._prog_bar.pack(side="left")
            self._prog_lbl.pack(side="left", padx=4)
        frac = done / total if total else 0
        self._prog_bar.set(frac)
        self._prog_lbl.configure(text=f"{done}/{total} pairs")

    def hide_progress(self):
        self._prog_frame.pack_forget()

    # ── Load results ──────────────────────────────────────────────────────────
    def load_result(self, result):
        self._all_pairs = result.pairs
        self.hide_progress()

        flagged = len([p for p in result.pairs if p.similarity >= self._threshold])
        self._stat_labels["total"].configure(text=str(result.total))
        self._stat_labels["flagged"].configure(
            text=str(flagged),
            text_color=COLOR_PRIMARY if flagged else COLOR_DIM)
        self._stat_labels["high"].configure(
            text=str(result.high),
            text_color=COLOR_ERROR if result.high else COLOR_DIM)
        self._stat_labels["medium"].configure(
            text=str(result.medium),
            text_color=COLOR_WARNING if result.medium else COLOR_DIM)

        self._render_rows(result.pairs)

    # ── Threshold slider ──────────────────────────────────────────────────────
    def _on_threshold_change(self, val=None):
        v = self._thresh_var.get()
        self._thresh_lbl.configure(text=f"{v}%")
        self._threshold = v / 100
        if self._all_pairs:
            self._render_rows(self._all_pairs)

    # ── Row rendering (text-widget based — very fast) ─────────────────────────
    def _render_rows(self, pairs: list):
        filtered = [p for p in pairs if p.similarity >= self._threshold]
        shown    = filtered[:_MAX_ROWS]

        self._count_lbl.configure(
            text=f"Showing {len(shown)} of {len(filtered)} pairs above threshold"
            + (f"  (capped at {_MAX_ROWS})" if len(filtered) > _MAX_ROWS else "")
        )

        lines: list[tuple[str, str]] = []   # (line_text, tag)

        if not shown:
            lines.append(("  No suspicious pairs found at this threshold. ✓\n", "low"))
        else:
            for i, p in enumerate(shown):
                sim_pct = p.similarity * 100
                tag = "high" if sim_pct >= 80 else "medium" if sim_pct >= 60 else "low"
                bg  = "even" if i % 2 == 0 else "odd"

                line = (
                    f"  {i+1:<4}"
                    f"{p.roll_a:<14}"
                    f"{p.roll_b:<14}"
                    f"{p.file_a[:20]:<22}"
                    f"{p.file_b[:20]:<22}"
                    f"{sim_pct:>7.1f}%   "
                    f"{p.label}\n"
                )
                lines.append((line, tag))

        # Write all at once — one bulk insert is fast
        self._text.configure(state="normal")
        self._text.delete("1.0", "end")
        for line, tag in lines:
            start = self._text.index("end")
            self._text.insert("end", line)
            end = self._text.index("end")
            self._text.tag_add(tag, start, end)
        self._text.configure(state="disabled")

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _write_text(self, text: str, tag: str = "low"):
        self._text.configure(state="normal")
        self._text.delete("1.0", "end")
        self._text.insert("end", text, tag)
        self._text.configure(state="disabled")

    def clear(self):
        self._all_pairs = []
        self.hide_progress()
        self._show_placeholder()
        for lbl in self._stat_labels.values():
            lbl.configure(text="—", text_color=COLOR_DIM)
        self._count_lbl.configure(text="")
