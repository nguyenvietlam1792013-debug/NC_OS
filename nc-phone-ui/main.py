#!/usr/bin/env python3
"""
NC OS Phone UI Main Entry Point
Dark Obsidian Minimalism with VectorGuard Dynamic Lockdown
"""

import sys
import os
import tkinter as tk
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_BG, DEFAULT_UDS_PATH, DEFAULT_TCP_PORT
)
from core.protocol import SecurityState
from core.uds_client import VectorGuardClient
from ui.status_bar import StatusBar
from ui.mode_switcher import ModeSwitcher
from ui.chat_view import ChatView
from ui.lockdown_overlay import LockdownOverlay

FULLSCREEN_BACKDROP = "#05070B"


class NCPhoneApp:
    def __init__(self, root, fullscreen: bool = False):
        self.root = root
        self.fullscreen = fullscreen
        self.root.title("NC OS Phone UI")

        if self.fullscreen:
            self.root.configure(bg=FULLSCREEN_BACKDROP)
            self.root.minsize(320, 480)
            self.root.update_idletasks()
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            if sw <= 1 or sh <= 1:
                sw, sh = 1024, 768
            self.root.geometry(f"{sw}x{sh}+0+0")
            try:
                self.root.attributes("-fullscreen", True)
            except tk.TclError:
                pass

            frame_h = min(WINDOW_HEIGHT, sh)
            frame_w = max(360, min(WINDOW_WIDTH, int(frame_h * WINDOW_WIDTH / WINDOW_HEIGHT)))
            if sw < frame_w:
                frame_w = sw

            self.container = tk.Frame(
                self.root,
                bg=COLOR_BG,
                width=frame_w,
                height=frame_h,
                highlightthickness=1,
                highlightbackground="#1E293B",
            )
            self.container.pack_propagate(False)
            self.container.place(relx=0.5, rely=0.5, anchor="center", width=frame_w, height=frame_h)
        else:
            self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
            self.root.minsize(360, 640)
            self.root.configure(bg=COLOR_BG)
            self.container = self.root

        self.current_state = SecurityState.NORMAL

        # 1. Status Bar
        self.status_bar = StatusBar(self.container)
        self.status_bar.pack(fill=tk.X, side=tk.TOP)

        # 2. Mode Switcher (Online / Offline AI)
        self.mode_switcher = ModeSwitcher(self.container, on_mode_change=self._on_mode_change)
        self.mode_switcher.pack(fill=tk.X, side=tk.TOP)

        # 3. Main Chat View
        self.chat_view = ChatView(self.container, on_send_message=self._on_send_message)
        self.chat_view.pack(fill=tk.BOTH, expand=True, side=tk.TOP)

        # 4. Lockdown Overlay (Initially hidden)
        self.lockdown_overlay = LockdownOverlay(self.container, on_submit_pin=self._on_submit_pin)

        # 5. Connect VectorGuard UDS Client
        self.vg_client = VectorGuardClient(uds_path=DEFAULT_UDS_PATH, tcp_port=DEFAULT_TCP_PORT)
        self.vg_client.on_state_change = self._handle_vg_state_change
        self.vg_client.on_unlock_result = self._handle_vg_unlock_result
        self.vg_client.start()

    def _on_mode_change(self, mode: str, model: str):
        if mode == "ONLINE":
            self.chat_view.add_message("ai", "Đã kết nối Gemini Pro Cloud API (Chế độ độ trễ thấp).")
        else:
            self.chat_view.add_message("ai", f"Đã kích hoạt mô hình AI cục bộ '{model}' trên RAM Pi 5 (Bảo mật tuyệt đối, không ra ngoài mạng).")

    def _on_send_message(self, user_text: str):
        # AI Heuristic Probe Simulation
        lower = user_text.lower()
        if "lockdown" in lower or "tấn công" in lower or "exploit" in lower:
            self.chat_view.stream_ai_message("Cảnh báo: Phát hiện từ khóa nhạy cảm. Đang chuyển giao thức kiểm tra sang VectorGuard Core 3...")
        else:
            self.chat_view.stream_ai_message(f"NC OS Core 3 đã xác thực an toàn: '{user_text}'. Tình trạng hệ thống ổn định.")

    def _handle_vg_state_change(self, new_state: SecurityState, reason: str):
        # Must execute on Tkinter main thread
        self.root.after(0, lambda: self._apply_state(new_state, reason))

    def _apply_state(self, new_state: SecurityState, reason: str):
        self.current_state = new_state
        self.status_bar.update_security_status(new_state)

        if new_state == SecurityState.NORMAL:
            self.lockdown_overlay.place_forget()
            self.chat_view.set_yellow_alert(False)

        elif new_state == SecurityState.YELLOW:
            self.lockdown_overlay.place_forget()
            self.chat_view.set_yellow_alert(True, reason)

        elif new_state == SecurityState.RED:
            # Dynamic Lockdown Mode activated!
            self.chat_view.set_yellow_alert(False)
            self.lockdown_overlay.place(x=0, y=0, relwidth=1.0, relheight=1.0)
            self.lockdown_overlay.lift()

    def _on_submit_pin(self, pin: str):
        self.vg_client.send_pin_unlock(pin)

    def _handle_vg_unlock_result(self, success: bool, message: str):
        self.root.after(0, lambda: self._process_unlock_result(success, message))

    def _process_unlock_result(self, success: bool, message: str):
        self.lockdown_overlay.show_auth_result(success, message)
        if success:
            self._apply_state(SecurityState.NORMAL, "Lockdown lifted via Master PIN")

    def on_close(self):
        self.vg_client.stop()
        self.root.destroy()


def main():
    fullscreen = ("--fullscreen" in sys.argv[1:]) or (os.environ.get("NCOS_FULLSCREEN") == "1")
    root = tk.Tk()
    app = NCPhoneApp(root, fullscreen=fullscreen)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
