"""
Dynamic Lockdown Overlay for NC OS Phone UI
Instantly isolates session when VectorGuard triggers RED state
Enforces Master PIN input and sends authentication packet back via UDS socket
"""

import tkinter as tk
from config import (
    COLOR_LOCKDOWN, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_CARD
)

class LockdownOverlay(tk.Frame):
    def __init__(self, master, on_submit_pin=None, **kwargs):
        super().__init__(master, bg="#2A0A0A", highlightthickness=2, highlightbackground=COLOR_LOCKDOWN, **kwargs)
        self.on_submit_pin = on_submit_pin
        self.current_pin = ""

        # Title & Warning Icon
        self.lbl_icon = tk.Label(
            self,
            text="⚠",
            font=("Segoe UI", 32),
            fg=COLOR_LOCKDOWN,
            bg="#2A0A0A"
        )
        self.lbl_icon.pack(pady=(40, 10))

        self.lbl_title = tk.Label(
            self,
            text="NC-VECTORGUARD LOCKDOWN",
            font=("Segoe UI", 16, "bold"),
            fg=COLOR_LOCKDOWN,
            bg="#2A0A0A"
        )
        self.lbl_title.pack(pady=4)

        self.lbl_desc = tk.Label(
            self,
            text="CẢNH BÁO BẢO MẬT CẤP ĐỘ ĐỎ: CORE 3 PHÁT HIỆN XÂM NHẬP\nToàn bộ dữ liệu chat đã được mã hóa và cô lập.\nNhập Mã PIN Tối Cao để khôi phục quyền truy cập.",
            font=("Segoe UI", 9),
            fg=COLOR_TEXT_PRIMARY,
            bg="#2A0A0A",
            justify=tk.CENTER
        )
        self.lbl_desc.pack(padx=20, pady=(6, 20))

        # PIN Display Box (Masked)
        self.pin_display = tk.Label(
            self,
            text="• • • •",
            font=("Segoe UI", 24, "bold"),
            fg=COLOR_TEXT_PRIMARY,
            bg="#180404",
            width=12,
            pady=8
        )
        self.pin_display.pack(pady=10)

        # Status / Feedback label
        self.lbl_status = tk.Label(
            self,
            text="Yêu cầu xác thực Master PIN",
            font=("Segoe UI", 8),
            fg=COLOR_TEXT_SECONDARY,
            bg="#2A0A0A"
        )
        self.lbl_status.pack(pady=(2, 16))

        # Numeric Keypad (3x4 Grid)
        self.keypad_frame = tk.Frame(self, bg="#2A0A0A")
        self.keypad_frame.pack(pady=10)

        keys = [
            ['1', '2', '3'],
            ['4', '5', '6'],
            ['7', '8', '9'],
            ['CLR', '0', 'ENTER']
        ]

        for r, row in enumerate(keys):
            for c, key in enumerate(row):
                btn = tk.Button(
                    self.keypad_frame,
                    text=key,
                    font=("Segoe UI", 12, "bold"),
                    bg="#450A0A" if key == 'ENTER' else "#2D1212",
                    fg=COLOR_TEXT_PRIMARY,
                    activebackground="#5A1515",
                    activeforeground=COLOR_TEXT_PRIMARY,
                    relief=tk.FLAT,
                    bd=0,
                    width=6,
                    height=2,
                    cursor="hand2",
                    command=lambda k=key: self._handle_key(k)
                )
                btn.grid(row=r, column=c, padx=6, pady=6)

    def _handle_key(self, key: str):
        if key == 'CLR':
            self.current_pin = ""
            self._update_display()
        elif key == 'ENTER':
            if len(self.current_pin) > 0:
                self.lbl_status.config(text="Đang gửi gói tin giải mã UDS...", fg=COLOR_TEXT_PRIMARY)
                if self.on_submit_pin:
                    self.on_submit_pin(self.current_pin)
        else:
            if len(self.current_pin) < 8:
                self.current_pin += key
                self._update_display()

    def _update_display(self):
        if not self.current_pin:
            self.pin_display.config(text="• • • •")
        else:
            self.pin_display.config(text="● " * len(self.current_pin))

    def show_auth_result(self, success: bool, message: str):
        if success:
            self.lbl_status.config(text=message, fg="#10B981")
            self.current_pin = ""
            self._update_display()
        else:
            self.lbl_status.config(text=message, fg=COLOR_LOCKDOWN)
            self.current_pin = ""
            self._update_display()
