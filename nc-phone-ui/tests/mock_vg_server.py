#!/usr/bin/env python3
"""
NC OS VectorGuard Mock UDS / TCP Server
Standalone testing harness for ChatBox UI and Dynamic Lockdown Protocol
Simulates Core 3 Daemon with keyboard controls:
 [1] NORMAL (Safe Shield Green #10B981)
 [2] YELLOW (Warning Alert Yellow #F59E0B)
 [3] RED    (Dynamic Lockdown Red #EF4444)
 [4] Test PIN Verification
 [Q] Quit
"""

import sys
import os
import socket
import select
import threading
import time
import hashlib

# Ensure parent directory is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.protocol import (
    HEADER_SIZE,
    SecurityState,
    MessageType,
    pack_header,
    unpack_header,
    unpack_pin_unlock_response,
)

MASTER_PIN_HASH = hashlib.sha256("1337".encode('utf-8')).hexdigest()

class MockVectorGuardServer:
    def __init__(self, uds_path="/tmp/vectorguard.sock", tcp_port=9099):
        self.uds_path = uds_path
        self.tcp_port = tcp_port
        self.clients = []
        self.clients_lock = threading.Lock()
        self.current_state = SecurityState.NORMAL
        self.running = False
        self.servers = []

    def start(self):
        self.running = True

        # 1. Bind UDS if on POSIX
        if hasattr(socket, 'AF_UNIX'):
            try:
                if os.path.exists(self.uds_path):
                    os.unlink(self.uds_path)
                s_uds = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                s_uds.bind(self.uds_path)
                s_uds.listen(5)
                self.servers.append(s_uds)
                print(f"[MockVG] Bound UDS Socket: {self.uds_path}")
            except Exception as e:
                print(f"[MockVG] UDS bind note: {e}")

        # 2. Bind TCP Loopback (Always available across Windows & Linux)
        try:
            s_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s_tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s_tcp.bind(("127.0.0.1", self.tcp_port))
            s_tcp.listen(5)
            self.servers.append(s_tcp)
            print(f"[MockVG] Bound TCP Fallback Socket: 127.0.0.1:{self.tcp_port}")
        except Exception as e:
            print(f"[MockVG] TCP bind error: {e}")

        # Worker thread to accept and listen
        self.listen_thread = threading.Thread(target=self._accept_loop, daemon=True)
        self.listen_thread.start()

    def set_state(self, state: SecurityState, reason: str):
        self.current_state = state
        self.broadcast(state, reason)

    def broadcast(self, state: SecurityState, reason: str):
        payload = reason.encode('utf-8')
        hdr = pack_header(MessageType.STATE_EVENT, state, len(payload))
        packet = hdr + payload

        with self.clients_lock:
            dead_clients = []
            for c in self.clients:
                try:
                    c.sendall(packet)
                except Exception:
                    dead_clients.append(c)
            for c in dead_clients:
                self.clients.remove(c)

        state_names = {SecurityState.NORMAL: "NORMAL (GREEN)", SecurityState.YELLOW: "YELLOW (AMBER)", SecurityState.RED: "RED (LOCKDOWN)"}
        print(f"\n[MockVG] >>> Broadcasted State: {state_names.get(state, str(state))} | Reason: {reason}")

    def _accept_loop(self):
        while self.running:
            try:
                readable, _, _ = select.select(self.servers, [], [], 0.5)
                for s in readable:
                    conn, addr = s.accept()
                    with self.clients_lock:
                        self.clients.append(conn)
                    print(f"\n[MockVG] Client connected from {addr}. Sending current state {self.current_state.name}...")
                    # Send initial state
                    init_msg = "Client Connected to Mock VectorGuard Core 3"
                    hdr = pack_header(MessageType.STATE_EVENT, self.current_state, len(init_msg))
                    conn.sendall(hdr + init_msg.encode('utf-8'))

                    # Client reader thread
                    threading.Thread(target=self._client_handler, args=(conn,), daemon=True).start()
            except Exception:
                break

    def _client_handler(self, conn):
        while self.running:
            try:
                hdr_data = conn.recv(HEADER_SIZE)
                if not hdr_data or len(hdr_data) < HEADER_SIZE:
                    break
                hdr = unpack_header(hdr_data)
                if not hdr:
                    continue

                payload = b""
                if hdr["payload_len"] > 0:
                    payload = conn.recv(hdr["payload_len"])

                if hdr["msg_type"] == MessageType.PIN_UNLOCK_REQ:
                    submitted_pin = payload.decode('utf-8', errors='ignore')
                    submitted_hash = hashlib.sha256(submitted_pin.encode('utf-8')).hexdigest()
                    valid = (submitted_hash == MASTER_PIN_HASH)

                    print(f"\n[MockVG] Received PIN Unlock Request: '{submitted_pin}' -> {'VALID (1337)' if valid else 'INVALID'}")

                    resp_msg = "AUTHENTICATION SUCCESSFUL: LOCKDOWN LIFTED" if valid else "INVALID MASTER PIN: ACCESS DENIED"
                    # Format: uint8 success + char[64] message
                    packed_body = (b"\x01" if valid else b"\x00") + resp_msg.encode('utf-8').ljust(64, b"\x00")[:64]
                    resp_hdr = pack_header(MessageType.PIN_UNLOCK_RESP, SecurityState.NORMAL if valid else SecurityState.RED, len(packed_body))
                    conn.sendall(resp_hdr + packed_body)

                    if valid:
                        self.set_state(SecurityState.NORMAL, "PIN Verified: Returning to Normal Mode")

            except Exception:
                break

        with self.clients_lock:
            if conn in self.clients:
                self.clients.remove(conn)

    def stop(self):
        self.running = False
        for s in self.servers:
            try:
                s.close()
            except Exception:
                pass
        if hasattr(socket, 'AF_UNIX') and os.path.exists(self.uds_path):
            try:
                os.unlink(self.uds_path)
            except Exception:
                pass

def interactive_cli():
    server = MockVectorGuardServer()
    server.start()

    print("\n" + "="*60)
    print(" NC OS VECTORGUARD MOCK UDS SERVER (CORE 3 SIMULATION) ")
    print("="*60)
    print(" Commands:")
    print("  [1] Send NORMAL State  (Shield Green  #10B981)")
    print("  [2] Send YELLOW State  (Shield Amber  #F59E0B)")
    print("  [3] Send RED State     (LOCKDOWN Red  #EF4444)")
    print("  [4] Submit Test PIN 1337 manually")
    print("  [q] Quit Server")
    print("="*60 + "\n")

    try:
        while True:
            cmd = input("MockVG> ").strip().lower()
            if cmd == '1':
                server.set_state(SecurityState.NORMAL, "All systems nominal on Core 3")
            elif cmd == '2':
                server.set_state(SecurityState.YELLOW, "Fanotify: Unauthorized read in /etc/shadow or prompt injection")
            elif cmd == '3':
                server.set_state(SecurityState.RED, "CRITICAL: Kernel integrity check failed on Core 3! INTRUSION DETECTED")
            elif cmd == '4':
                print("[MockVG] Expected Master PIN is: '1337'")
            elif cmd == 'q' or cmd == 'exit':
                break
    except KeyboardInterrupt:
        pass
    finally:
        print("\nStopping Mock Server...")
        server.stop()

if __name__ == "__main__":
    interactive_cli()
