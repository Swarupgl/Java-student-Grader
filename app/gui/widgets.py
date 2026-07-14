# Copyright (c) 2026 Swarup GL. All Rights Reserved.
# Unauthorised copying or redistribution of this file is prohibited.
# https://github.com/Swarupgl
"""
widgets.py — Reusable clean CTk widget components.
"""
import tkinter as tk
import customtkinter as ctk
from app.utils.config import *


class GlassCard(ctk.CTkFrame):
    def __init__(self, master, **kw):
        super().__init__(master, fg_color=COLOR_PANEL,
                         corner_radius=8, border_width=1,
                         border_color=COLOR_BORDER, **kw)


class SLabel(ctk.CTkLabel):
    """Small section label."""
    def __init__(self, master, text, color=None, **kw):
        super().__init__(master, text=text,
                         font=ctk.CTkFont("Segoe UI", 11),
                         text_color=color or COLOR_DIM,
                         anchor="w", **kw)


class PrimaryBtn(ctk.CTkButton):
    def __init__(self, master, text, icon="", **kw):
        super().__init__(master,
                         text=f"{icon}  {text}" if icon else text,
                         font=ctk.CTkFont("Segoe UI", 12, "bold"),
                         fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_H,
                         text_color="white", corner_radius=6, height=36, **kw)


class DangerBtn(ctk.CTkButton):
    def __init__(self, master, text, icon="", **kw):
        super().__init__(master,
                         text=f"{icon}  {text}" if icon else text,
                         font=ctk.CTkFont("Segoe UI", 12),
                         fg_color="#5A1A1A", hover_color="#6E2020",
                         text_color=COLOR_ERROR, corner_radius=6, height=34, **kw)


class SuccessBtn(ctk.CTkButton):
    def __init__(self, master, text, icon="", **kw):
        super().__init__(master,
                         text=f"{icon}  {text}" if icon else text,
                         font=ctk.CTkFont("Segoe UI", 12, "bold"),
                         fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_H,
                         text_color="white", corner_radius=6, height=36, **kw)


class OutlineBtn(ctk.CTkButton):
    def __init__(self, master, text, icon="", **kw):
        kw.setdefault("height", 32)
        super().__init__(master,
                         text=f"{icon}  {text}" if icon else text,
                         font=ctk.CTkFont("Segoe UI", 11),
                         fg_color="transparent", hover_color=COLOR_HIGHLIGHT,
                         text_color=COLOR_DIM, border_color=COLOR_BORDER,
                         border_width=1, corner_radius=6, **kw)


class StatusBadge(ctk.CTkLabel):
    _COLORS = {
        "idle":    (COLOR_DIM,     COLOR_PANEL),
        "running": (COLOR_WARNING, COLOR_PANEL),
        "success": (COLOR_SUCCESS, COLOR_PANEL),
        "partial": (COLOR_INFO,    COLOR_PANEL),
        "warning": (COLOR_WARNING, COLOR_PANEL),
        "error":   (COLOR_ERROR,   COLOR_PANEL),
        "done":    (COLOR_PRIMARY, COLOR_PANEL),
    }

    def __init__(self, master, **kw):
        super().__init__(master, text="● Idle",
                         font=ctk.CTkFont("Segoe UI", 10),
                         text_color=COLOR_DIM, fg_color=COLOR_PANEL,
                         corner_radius=4, padx=8, pady=2, **kw)

    def set(self, status: str, label: str = None):
        tc, bg = self._COLORS.get(status, self._COLORS["idle"])
        self.configure(text=f"● {(label or status).title()}",
                       text_color=tc, fg_color=bg)


class Divider(ctk.CTkFrame):
    def __init__(self, master, **kw):
        super().__init__(master, fg_color=COLOR_BORDER, height=1, **kw)


class ScoreRing(ctk.CTkFrame):
    """A score display widget with a large number and label."""
    def __init__(self, master, title: str, color: str = COLOR_TEXT, **kw):
        super().__init__(master, fg_color=COLOR_CARD,
                         corner_radius=6, border_width=1,
                         border_color=COLOR_BORDER, **kw)
        self._color = color
        SLabel(self, text=title, color=COLOR_DIM).pack(pady=(8, 0))
        self._val = ctk.CTkLabel(self, text="—",
                                 font=ctk.CTkFont("Segoe UI", 20, "bold"),
                                 text_color=color)
        self._val.pack(pady=(2, 8))

    def set(self, value, color: str = None):
        self._val.configure(text=str(value),
                            text_color=color or self._color)
