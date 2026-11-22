"""
Status Bar Component for NC Phone UI
Displays: Clock, Battery/Cellular, Pi 5 RAM/CPU, and VectorGuard Shield Status
"""

import tkinter as tk
from config import (
    COLOR_BG, COLOR_CARD, COLOR_BORDER, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, COLOR_SAFE, COLOR_WARN, COLOR_LOCKDOWN
)
from core.protocol import SecurityState

class StatusBar(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=COLOR_CARD, highlightthickness=1, highlightbackground=COLOR_BORDER, height=44, **kwargs)
        self.pack_propagate(False)

        # Left: Hardware Metrics (Pi 5 8GB Enclave)
        self.left_frame = tk.Frame(self, bg=COLOR_CARD)
        self.left_frame.pack(side=tk.LEFT, padx=12, fill=tk.Y)

        self.lbl_hw = tk.Label(
            self.left_frame,
            text="PI 5 | 8GB | C3:ISO",
            font=("Segoe UI", 8, "bold"),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_CARD
        )
        self.lbl_hw.pack(side=tk.LEFT)

        # Center: Clock & Connection
        self.center_frame = tk.Frame(self, bg=COLOR_CARD)
        self.center_frame.pack(side=tk.LEFT, expand=True)

        self.lbl_time = tk.Label(
            self.center_frame,
            text="00:00",
            font=("Segoe UI", 10, "bold"),
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_CARD
        )
        self.lbl_time.pack(anchor="center")

        # Right: VectorGuard Real-time Shield
        self.right_frame = tk.Frame(self, bg=COLOR_CARD)
        self.right_frame.pack(side=tk.RIGHT, padx=12, fill=tk.Y)

        self.shield_canvas = tk.Canvas(self.right_frame, width=16, height=16, bg=COLOR_CARD, highlightthickness=0)
        self.shield_canvas.pack(side=tk.LEFT, padx=(0, 6), pady=14)
        self.shield_circle = self.shield_canvas.create_oval(2, 2, 14, 14, fill=COLOR_SAFE, outline="")

        self.lbl_shield = tk.Label(
            self.right_frame,
            text="NORMAL",
            font=("Segoe UI", 9, "bold"),
            fg=COLOR_SAFE,
            bg=COLOR_CARD
        )
        self.lbl_shield.pack(side=tk.LEFT)

        self._update_clock()

    def update_security_status(self, state: SecurityState):
        if state == SecurityState.NORMAL:
            color = COLOR_SAFE
            text = "SAFE"
        elif state == SecurityState.YELLOW:
            color = COLOR_WARN
            text = "PROBE"
        else:
            color = COLOR_LOCKDOWN
            text = "LOCKDOWN"

        self.shield_canvas.itemconfig(self.shield_circle, fill=color)
        self.lbl_shield.config(text=text, fg=color)

    def _update_clock(self):
        import time
        current_time = time.strftime("%H:%M")
        self.lbl_time.config(text=current_time)
        self.after(1000, self._update_clock)
