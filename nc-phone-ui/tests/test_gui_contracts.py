#!/usr/bin/env python3
"""
Black-box contract & acceptance tests for NC OS Phone UI (`nc-phone-ui`).
Tests:
  1. VectorGuard binary IPC protocol packing/unpacking (`core.protocol`).
  2. Live UDS / TCP client-server handshake, state broadcasts, and PIN unlock
     with `MockVectorGuardServer` (`core.uds_client` + `tests.mock_vg_server`).
  3. Portrait phone frame scaling math & CLI `--fullscreen` / `NCOS_FULLSCREEN`
     contract (`main.py`), plus thread-safe UI streaming (`ui.chat_view`).
"""

import ast
import os
import socket
import struct
import sys
import tempfile
import threading
import time
import unittest

NC_PHONE_UI_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if NC_PHONE_UI_DIR not in sys.path:
    sys.path.insert(0, NC_PHONE_UI_DIR)

from config import WINDOW_HEIGHT, WINDOW_WIDTH  # noqa: E402
from core.protocol import (  # noqa: E402
    HEADER_SIZE,
    PROTOCOL_MAGIC,
    MessageType,
    SecurityState,
    pack_header,
    pack_pin_unlock_request,
    unpack_header,
    unpack_pin_unlock_response,
)
from core.uds_client import VectorGuardClient  # noqa: E402
from tests.mock_vg_server import MockVectorGuardServer  # noqa: E402


def _free_tcp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TestProtocolContracts(unittest.TestCase):
    def test_header_constants_and_roundtrip(self):
        self.assertEqual(HEADER_SIZE, 8)
        self.assertEqual(PROTOCOL_MAGIC, 0x5647)

        for state in (SecurityState.NORMAL, SecurityState.YELLOW, SecurityState.RED):
            for msg_type in (
                MessageType.STATE_EVENT,
                MessageType.PIN_UNLOCK_REQ,
                MessageType.PIN_UNLOCK_RESP,
                MessageType.PING,
                MessageType.PONG,
            ):
                raw = pack_header(msg_type, state, 42)
                self.assertEqual(len(raw), HEADER_SIZE)
                parsed = unpack_header(raw)
                self.assertIsNotNone(parsed)
                self.assertEqual(parsed["magic"], PROTOCOL_MAGIC)
                self.assertEqual(parsed["msg_type"], msg_type)
                self.assertEqual(parsed["state"], state)
                self.assertEqual(parsed["payload_len"], 42)

    def test_rejects_short_or_bad_magic_header(self):
        self.assertIsNone(unpack_header(b"\x00" * 7))
        bad = struct.pack("<HBBI", 0xDEAD, MessageType.STATE_EVENT, SecurityState.NORMAL, 0)
        self.assertIsNone(unpack_header(bad))

    def test_pin_request_and_response_roundtrip(self):
        pkt = pack_pin_unlock_request("1337")
        hdr = unpack_header(pkt[:HEADER_SIZE])
        self.assertEqual(hdr["msg_type"], MessageType.PIN_UNLOCK_REQ)
        self.assertEqual(hdr["state"], SecurityState.RED)
        self.assertEqual(hdr["payload_len"], 4)
        self.assertEqual(pkt[HEADER_SIZE:], b"1337")

        ok_payload = b"\x01" + b"UNLOCKED".ljust(64, b"\x00")
        ok, msg = unpack_pin_unlock_response(ok_payload)
        self.assertTrue(ok)
        self.assertEqual(msg, "UNLOCKED")

        fail_payload = b"\x00" + b"DENIED".ljust(64, b"\x00")
        ok, msg = unpack_pin_unlock_response(fail_payload)
        self.assertFalse(ok)
        self.assertEqual(msg, "DENIED")


class TestUdsClientWithMockServer(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.uds_path = os.path.join(self.tmpdir.name, "vg_test.sock")
        self.tcp_port = _free_tcp_port()
        self.server = MockVectorGuardServer(uds_path=self.uds_path, tcp_port=self.tcp_port)
        self.server.start()
        # Give accept thread a brief moment to bind sockets
        time.sleep(0.05)

    def tearDown(self):
        self.server.stop()
        self.tmpdir.cleanup()

    def test_state_broadcasts_and_pin_unlock_flow(self):
        states = []
        unlocks = []
        ev_state = threading.Event()
        ev_unlock = threading.Event()

        def on_state(st, reason):
            states.append((st, reason))
            ev_state.set()

        def on_unlock(ok, msg):
            unlocks.append((ok, msg))
            ev_unlock.set()

        client = VectorGuardClient(uds_path=self.uds_path, tcp_port=self.tcp_port)
        client.on_state_change = on_state
        client.on_unlock_result = on_unlock
        client.start()
        try:
            # 1. Initial connection event
            self.assertTrue(ev_state.wait(timeout=3.0), "Did not receive initial STATE_EVENT")
            self.assertEqual(states[-1][0], SecurityState.NORMAL)

            # 2. YELLOW alert broadcast
            ev_state.clear()
            self.server.set_state(SecurityState.YELLOW, "Probe alert")
            self.assertTrue(ev_state.wait(timeout=3.0), "Did not receive YELLOW state")
            self.assertEqual(states[-1], (SecurityState.YELLOW, "Probe alert"))

            # 3. RED lockdown broadcast
            ev_state.clear()
            self.server.set_state(SecurityState.RED, "Intrusion detected")
            self.assertTrue(ev_state.wait(timeout=3.0), "Did not receive RED state")
            self.assertEqual(states[-1], (SecurityState.RED, "Intrusion detected"))

            # 4. Invalid PIN rejected
            ev_unlock.clear()
            client.send_pin_unlock("0000")
            self.assertTrue(ev_unlock.wait(timeout=3.0), "Did not receive PIN_UNLOCK_RESP for bad PIN")
            self.assertFalse(unlocks[-1][0])

            # 5. Valid PIN (1337) lifts lockdown back to NORMAL
            ev_unlock.clear()
            ev_state.clear()
            client.send_pin_unlock("1337")
            self.assertTrue(ev_unlock.wait(timeout=3.0), "Did not receive PIN_UNLOCK_RESP for valid PIN")
            self.assertTrue(unlocks[-1][0])
            self.assertTrue(ev_state.wait(timeout=3.0), "Did not receive NORMAL transition after valid PIN")
            self.assertEqual(states[-1][0], SecurityState.NORMAL)
        finally:
            client.stop()

    def test_offline_mock_pin_fallback(self):
        results = []
        client = VectorGuardClient(uds_path="/nonexistent/vg.sock", tcp_port=_free_tcp_port())
        client.on_unlock_result = lambda ok, msg: results.append((ok, msg))
        client.send_pin_unlock("9999")
        client.send_pin_unlock("1337")
        self.assertEqual([r[0] for r in results], [False, True])


class TestGuiFullscreenAndThreadSafetyContracts(unittest.TestCase):
    def test_portrait_frame_scaling_fits_qemu_resolutions(self):
        # Verify 9:19.5 portrait frame fits cleanly within 1024x768 and 800x600 QEMU screens
        for sw, sh in ((1024, 768), (800, 600), (1920, 1080)):
            frame_h = min(WINDOW_HEIGHT, sh)
            frame_w = max(360, min(WINDOW_WIDTH, int(frame_h * WINDOW_WIDTH / WINDOW_HEIGHT)))
            self.assertLessEqual(frame_h, sh)
            self.assertLessEqual(frame_w, sw)
            self.assertGreaterEqual(frame_w, 360)

    def test_main_supports_fullscreen_flag_and_env(self):
        main_path = os.path.join(NC_PHONE_UI_DIR, "main.py")
        with open(main_path, "r", encoding="utf-8") as f:
            src = f.read()
        self.assertIn("--fullscreen", src)
        self.assertIn("NCOS_FULLSCREEN", src)
        self.assertIn("-fullscreen", src)

    def test_chat_view_stream_uses_after_for_thread_safety(self):
        chat_path = os.path.join(NC_PHONE_UI_DIR, "ui", "chat_view.py")
        with open(chat_path, "r", encoding="utf-8") as f:
            src = f.read()
        tree = ast.parse(src, filename=chat_path)

        stream_fn = None
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "stream_ai_message":
                stream_fn = node
                break
        self.assertIsNotNone(stream_fn, "ChatView.stream_ai_message not found")

        # Locate inner _stream worker function and ensure it schedules via .after(...)
        inner_stream = None
        for node in ast.walk(stream_fn):
            if isinstance(node, ast.FunctionDef) and node.name == "_stream":
                inner_stream = node
                break
        self.assertIsNotNone(inner_stream, "_stream worker function not found")

        calls = [
            n.func.attr
            for n in ast.walk(inner_stream)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
        ]
        self.assertIn("after", calls, "Background _stream thread must schedule Tk updates via self.after(...)")
        self.assertNotIn(
            "update_idletasks",
            calls,
            "Background _stream thread must not call canvas.update_idletasks() directly off the main thread",
        )

    def test_tkinter_fullscreen_smoke_when_display_available(self):
        if sys.platform.startswith("linux") and not os.environ.get("DISPLAY"):
            self.skipTest("No X11 DISPLAY available for live Tkinter smoke test")
        try:
            import tkinter as tk
            from main import NCPhoneApp
        except Exception as exc:
            self.skipTest(f"Tkinter unavailable in current test environment: {exc}")

        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display initialization skipped: {exc}")

        try:
            app = NCPhoneApp(root, fullscreen=True)
            root.update_idletasks()
            self.assertTrue(hasattr(app, "status_bar"))
            self.assertTrue(hasattr(app, "chat_view"))
            self.assertTrue(hasattr(app, "lockdown_overlay"))
        finally:
            try:
                app.on_close()
            except Exception:
                try:
                    root.destroy()
                except Exception:
                    pass


if __name__ == "__main__":
    unittest.main(verbosity=2)
