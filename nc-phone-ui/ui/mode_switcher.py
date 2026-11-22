"""
Mode Switcher Component
Toggle between Online (Cloud Gemini Pro) and Offline (Local LLM on Pi 5)
Calculates and displays real-time available memory for Raspberry Pi 5 8GB
"""

import tkinter as tk
from tkinter import ttk
from config import (
    COLOR_CARD, COLOR_BORDER, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    COLOR_AI_ACCENT, TOTAL_RAM_MB, OFFLINE_MODEL_RAM_MB
)

class ModeSwitcher(tk.Frame):
    def __init__(self, master, on_mode_change=None, **kwargs):
        super().__init__(master, bg=COLOR_CARD, highlightthickness=1, highlightbackground=COLOR_BORDER, height=88, **kwargs)
        self.pack_propagate(False)
        self.on_mode_change = on_mode_change

        self.mode_var = tk.StringVar(value="ONLINE") # ONLINE or OFFLINE
        self.model_var = tk.StringVar(value="TinyLlama-1.1B")

        # Top Row: Mode Buttons
        top_row = tk.Frame(self, bg=COLOR_CARD)
        top_row.pack(fill=tk.X, padx=12, pady=(8, 4))

        self.btn_online = tk.Button(
            top_row,
            text="● ONLINE (Gemini)",
            font=("Segoe UI", 8, "bold"),
            bg=COLOR_AI_ACCENT,
            fg="#0B0E14",
            activebackground=COLOR_AI_ACCENT,
            relief=tk.FLAT,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=lambda: self._set_mode("ONLINE")
        )
        self.btn_online.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_offline = tk.Button(
            top_row,
            text="○ OFFLINE (Local AI)",
            font=("Segoe UI", 8),
            bg="#1E293B",
            fg=COLOR_TEXT_SECONDARY,
            activebackground="#2A374A",
            relief=tk.FLAT,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=lambda: self._set_mode("OFFLINE")
        )
        self.btn_offline.pack(side=tk.LEFT)

        # Bottom Row: Model Selector & RAM Stats
        bot_row = tk.Frame(self, bg=COLOR_CARD)
        bot_row.pack(fill=tk.X, padx=12, pady=(4, 8))

        self.lbl_ram_info = tk.Label(
            bot_row,
            text=f"RAM: 8192 MB (Available: 6850 MB)",
            font=("Segoe UI", 8),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_CARD
        )
        self.lbl_ram_info.pack(side=tk.LEFT)

        self.model_dropdown = ttk.Combobox(
            bot_row,
            textvariable=self.model_var,
            values=list(OFFLINE_MODEL_RAM_MB.keys()),
            state="disabled",
            width=16,
            font=("Segoe UI", 8)
        )
        self.model_dropdown.pack(side=tk.RIGHT)
        self.model_dropdown.bind("<<ComboboxSelected>>", self._on_model_select)

    def _set_mode(self, mode: str):
        self.mode_var.set(mode)
        if mode == "ONLINE":
            self.btn_online.config(bg=COLOR_AI_ACCENT, fg="#0B0E14", font=("Segoe UI", 8, "bold"))
            self.btn_offline.config(bg="#1E293B", fg=COLOR_TEXT_SECONDARY, font=("Segoe UI", 8))
            self.model_dropdown.config(state="disabled")
            self.lbl_ram_info.config(text=f"RAM: 8192 MB (Cloud Accelerated)")
        else:
            self.btn_online.config(bg="#1E293B", fg=COLOR_TEXT_SECONDARY, font=("Segoe UI", 8))
            self.btn_offline.config(bg=COLOR_AI_ACCENT, fg="#0B0E14", font=("Segoe UI", 8, "bold"))
            self.model_dropdown.config(state="readonly")
            self._update_ram_calculation()

        if self.on_mode_change:
            self.on_mode_change(mode, self.model_var.get())

    def _on_model_select(self, event=None):
        self._update_ram_calculation()
        if self.on_mode_change:
            self.on_mode_change(self.mode_var.get(), self.model_var.get())

    def _update_ram_calculation(self):
        model = self.model_var.get()
        cost = OFFLINE_MODEL_RAM_MB.get(model, 1500)
        system_overhead = 1200
        free_ram = TOTAL_RAM_MB - cost - system_overhead
        self.lbl_ram_info.config(text=f"Local RAM Free: {free_ram} MB / {TOTAL_RAM_MB} MB")
