"""
Binary Protocol Definitions for VectorGuard IPC
Sync with vectorguard-daemon/include/vg_protocol.hpp
"""

import struct
from enum import IntEnum

PROTOCOL_MAGIC = 0x5647 # 'VG' in uint16 little-endian

class SecurityState(IntEnum):
    NORMAL = 0x01   # Emerald Green (#10B981) - Safe
    YELLOW = 0x02   # Amber Warning (#F59E0B) - Suspicious Activity
    RED    = 0x03   # Crimson Alert (#EF4444) - Dynamic Lockdown

class MessageType(IntEnum):
    STATE_EVENT     = 0x10  # Daemon -> UI: State notification
    PIN_UNLOCK_REQ  = 0x20  # UI -> Daemon: Submit Master PIN
    PIN_UNLOCK_RESP = 0x21  # Daemon -> UI: Auth response
    PING            = 0x30
    PONG            = 0x31

# Header: Magic (uint16), MsgType (uint8), State (uint8), PayloadLen (uint32) = 8 bytes
HEADER_FORMAT = "<HBB I"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)

def pack_header(msg_type: MessageType, state: SecurityState, payload_len: int) -> bytes:
    return struct.pack(HEADER_FORMAT, PROTOCOL_MAGIC, int(msg_type), int(state), payload_len)

def unpack_header(data: bytes):
    if len(data) < HEADER_SIZE:
        return None
    magic, msg_type, state, payload_len = struct.unpack(HEADER_FORMAT, data[:HEADER_SIZE])
    if magic != PROTOCOL_MAGIC:
        return None
    return {
        "magic": magic,
        "msg_type": MessageType(msg_type) if msg_type in MessageType._value2member_map_ else msg_type,
        "state": SecurityState(state) if state in SecurityState._value2member_map_ else state,
        "payload_len": payload_len
    }

def pack_pin_unlock_request(pin: str) -> bytes:
    payload = pin.encode('utf-8')
    hdr = pack_header(MessageType.PIN_UNLOCK_REQ, SecurityState.RED, len(payload))
    return hdr + payload

def unpack_pin_unlock_response(payload: bytes):
    # struct PinUnlockResponse: success (uint8), message (64s)
    if len(payload) < 65:
        success = payload[0] if len(payload) > 0 else 0
        msg = payload[1:].decode('utf-8', errors='ignore')
        return success == 1, msg
    success, raw_msg = struct.unpack("<B64s", payload[:65])
    return (success == 1), raw_msg.decode('utf-8', errors='ignore').rstrip('\x00')
