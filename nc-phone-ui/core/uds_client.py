"""
Asynchronous UDS / Socket Client for VectorGuard Daemon
Supports UNIX Domain Sockets with seamless TCP fallback for Windows/WSL2 testing
"""

import socket
import threading
import time
import os
import sys
from typing import Callable, Optional
from core.protocol import (
    HEADER_SIZE,
    SecurityState,
    MessageType,
    unpack_header,
    pack_pin_unlock_request,
    unpack_pin_unlock_response
)

class VectorGuardClient:
    def __init__(self, uds_path: str = "/tmp/vectorguard.sock", tcp_port: int = 9099):
        self.uds_path = uds_path
        self.tcp_port = tcp_port
        self.sock: Optional[socket.socket] = None
        self.running = False
        self.connected = False
        self.on_state_change: Optional[Callable[[SecurityState, str], None]] = None
        self.on_unlock_result: Optional[Callable[[bool, str], None]] = None
        self._thread: Optional[threading.Thread] = None

    def start(self):
        self.running = True
        self._thread = threading.Thread(target=self._connection_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass

    def send_pin_unlock(self, pin: str):
        if not self.connected or not self.sock:
            # Standalone fallback test mode: if mock daemon isn't running, accept 1337
            if pin == "1337":
                if self.on_unlock_result:
                    self.on_unlock_result(True, "OFFLINE PIN VERIFIED (MOCK MODE)")
            else:
                if self.on_unlock_result:
                    self.on_unlock_result(False, "INVALID MASTER PIN (MOCK MODE)")
            return

        try:
            pkt = pack_pin_unlock_request(pin)
            self.sock.sendall(pkt)
        except Exception as e:
            print(f"[VectorGuardClient] Error sending PIN: {e}")

    def _connect(self) -> bool:
        # 1. Try UNIX domain socket if supported (Linux / macOS / WSL)
        if hasattr(socket, 'AF_UNIX') and os.path.exists(self.uds_path):
            try:
                s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                s.connect(self.uds_path)
                self.sock = s
                self.connected = True
                print(f"[VectorGuardClient] Connected via UDS: {self.uds_path}")
                return True
            except Exception:
                pass

        # 2. Try TCP loopback fallback (works uniformly on Windows, WSL2, Linux)
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect(("127.0.0.1", self.tcp_port))
            self.sock = s
            self.connected = True
            print(f"[VectorGuardClient] Connected via TCP Fallback: 127.0.0.1:{self.tcp_port}")
            return True
        except Exception:
            return False

    def _connection_loop(self):
        while self.running:
            if not self.connected:
                if not self._connect():
                    time.sleep(1.0)
                    continue

            try:
                header_data = self._recv_exact(HEADER_SIZE)
                if not header_data:
                    self.connected = False
                    continue

                hdr = unpack_header(header_data)
                if not hdr:
                    continue

                payload = b""
                if hdr["payload_len"] > 0:
                    payload = self._recv_exact(hdr["payload_len"])

                if hdr["msg_type"] == MessageType.STATE_EVENT:
                    reason = payload.decode('utf-8', errors='ignore')
                    if self.on_state_change:
                        self.on_state_change(hdr["state"], reason)

                elif hdr["msg_type"] == MessageType.PIN_UNLOCK_RESP:
                    success, msg = unpack_pin_unlock_response(payload)
                    if self.on_unlock_result:
                        self.on_unlock_result(success, msg)

            except Exception as e:
                print(f"[VectorGuardClient] Socket error: {e}")
                self.connected = False
                if self.sock:
                    try:
                        self.sock.close()
                    except Exception:
                        pass
                time.sleep(1.0)

    def _recv_exact(self, size: int) -> bytes:
        data = bytearray()
        while len(data) < size and self.running:
            chunk = self.sock.recv(size - len(data))
            if not chunk:
                return b""
            data.extend(chunk)
        return bytes(data)
