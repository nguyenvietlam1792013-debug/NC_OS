"""
Chat View Component with Streaming Text Simulation and Voice Input Button
Renders Dark Obsidian conversation bubbles
"""

import tkinter as tk
import time
import threading
from config import (
    COLOR_BG, COLOR_CARD, COLOR_BORDER, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, COLOR_AI_ACCENT, COLOR_AI_BUBBLE,
    COLOR_USER_BUBBLE, COLOR_WARN
)

class ChatView(tk.Frame):
    def __init__(self, master, on_send_message=None, **kwargs):
        super().__init__(master, bg=COLOR_BG, **kwargs)
        self.on_send_message = on_send_message

        # Warning Banner (Triggered by SecurityState.YELLOW)
        self.warn_banner = tk.Frame(self, bg="#3A2402", highlightthickness=1, highlightbackground=COLOR_WARN, height=36)
        self.warn_banner.pack(fill=tk.X, padx=12, pady=(6, 0))
        self.warn_banner.pack_forget() # Initially hidden

        self.lbl_warn = tk.Label(
            self.warn_banner,
            text="⚠ VECTORGUARD ALERT: SUSPICIOUS PROMPT DETECTED ON CORE 3",
            font=("Segoe UI", 8, "bold"),
            fg=COLOR_WARN,
            bg="#3A2402"
        )
        self.lbl_warn.pack(pady=8)

        # Chat History Container (Scrollable Canvas + Scrollbar aligned together)
        self.chat_container = tk.Frame(self, bg=COLOR_BG)
        self.chat_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=12, pady=8)

        self.canvas = tk.Canvas(self.chat_container, bg=COLOR_BG, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.chat_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLOR_BG)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(xscrollcommand=None, yscrollcommand=self.scrollbar.set)
        self.canvas.bind('<Configure>', lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width))

        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Input Area (Bar at Bottom)
        self.input_card = tk.Frame(self, bg=COLOR_CARD, highlightthickness=1, highlightbackground=COLOR_BORDER, height=56)
        self.input_card.pack(fill=tk.X, padx=12, pady=(0, 12))
        self.input_card.pack_propagate(False)

        # Mic Button
        self.btn_mic = tk.Button(
            self.input_card,
            text="MIC",
            font=("DejaVu Sans", 8, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXT_SECONDARY,
            activebackground="#1E293B",
            relief=tk.FLAT,
            bd=0,
            padx=8,
            cursor="hand2",
            command=self._on_voice_click
        )
        self.btn_mic.pack(side=tk.LEFT, padx=(8, 4), pady=8)

        # Text Entry
        self.entry_msg = tk.Entry(
            self.input_card,
            font=("Segoe UI", 10),
            bg=COLOR_CARD,
            fg=COLOR_TEXT_PRIMARY,
            insertbackground=COLOR_AI_ACCENT,
            relief=tk.FLAT,
            bd=0
        )
        self.entry_msg.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=8)
        self.entry_msg.bind("<Return>", lambda e: self._send())

        # Send Button
        self.btn_send = tk.Button(
            self.input_card,
            text="➤",
            font=("Segoe UI", 11, "bold"),
            bg=COLOR_AI_ACCENT,
            fg="#0B0E14",
            activebackground=COLOR_AI_ACCENT,
            relief=tk.FLAT,
            bd=0,
            padx=12,
            cursor="hand2",
            command=self._send
        )
        self.btn_send.pack(side=tk.RIGHT, padx=8, pady=8)

        # Add Initial Welcome Message
        self.add_message("ai", "Xin chào! Tôi là NC OS AI Assistant. Hệ thống VectorGuard đang bảo vệ phiên làm việc của bạn trên CPU Core 3.")

    def set_yellow_alert(self, active: bool, reason: str = ""):
        if active:
            if reason:
                self.lbl_warn.config(text=f"⚠ VG PROBE ALERT: {reason}")
            self.warn_banner.pack(fill=tk.X, padx=12, pady=(6, 0))
        else:
            self.warn_banner.pack_forget()

    def add_message(self, sender: str, text: str):
        is_user = (sender == "user")
        row = tk.Frame(self.scrollable_frame, bg=COLOR_BG)
        row.pack(fill=tk.X, pady=4)

        bubble_bg = COLOR_USER_BUBBLE if is_user else COLOR_AI_BUBBLE
        align = tk.RIGHT if is_user else tk.LEFT

        bubble = tk.Frame(row, bg=bubble_bg, padx=12, pady=8)
        bubble.pack(side=align, anchor="e" if is_user else "w")

        lbl = tk.Label(
            bubble,
            text=text,
            font=("Segoe UI", 9),
            fg=COLOR_TEXT_PRIMARY,
            bg=bubble_bg,
            wraplength=280,
            justify=tk.LEFT
        )
        lbl.pack()
        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1.0)
        return lbl

    def stream_ai_message(self, text: str):
        row = tk.Frame(self.scrollable_frame, bg=COLOR_BG)
        row.pack(fill=tk.X, pady=4)
        bubble = tk.Frame(row, bg=COLOR_AI_BUBBLE, padx=12, pady=8)
        bubble.pack(side=tk.LEFT, anchor="w")

        lbl = tk.Label(
            bubble,
            text="",
            font=("Segoe UI", 9),
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_AI_BUBBLE,
            wraplength=280,
            justify=tk.LEFT
        )
        lbl.pack()

        def _apply_chunk(chunk: str):
            try:
                if not self.winfo_exists() or not lbl.winfo_exists():
                    return
                lbl.config(text=chunk)
                self.canvas.update_idletasks()
                self.canvas.yview_moveto(1.0)
            except tk.TclError:
                pass

        def _stream():
            for i in range(1, len(text) + 1):
                try:
                    if not self.winfo_exists():
                        break
                    chunk = text[:i]
                    self.after(0, lambda c=chunk: _apply_chunk(c))
                except tk.TclError:
                    break
                time.sleep(0.015)

        threading.Thread(target=_stream, daemon=True).start()

    def _send(self):
        text = self.entry_msg.get().strip()
        if not text:
            return
        self.entry_msg.delete(0, tk.END)
        self.add_message("user", text)
        if self.on_send_message:
            self.on_send_message(text)

    def _on_voice_click(self):
        self.add_message("user", "[Nhập giọng nói: 'Kiểm tra trạng thái bảo mật Core 3']")
        if self.on_send_message:
            self.on_send_message("Kiểm tra trạng thái bảo mật Core 3")
