#pragma once

#include <cstdint>
#include <string>
#include <vector>

namespace vg {

constexpr uint16_t PROTOCOL_MAGIC = 0x5647; // 'VG' in ASCII

enum class SecurityState : uint8_t {
    NORMAL  = 0x01, // Shield Green (#10B981) - Safe
    YELLOW  = 0x02, // Shield Amber (#F59E0B) - Suspicious Probe / Alert
    RED     = 0x03  // Shield Red   (#EF4444) - Lockdown Mode
};

enum class MessageType : uint8_t {
    STATE_EVENT     = 0x10, // Server -> Client: Push security state change
    PIN_UNLOCK_REQ  = 0x20, // Client -> Server: Submit Master PIN for unlock
    PIN_UNLOCK_RESP = 0x21, // Server -> Client: PIN verification result
    PING            = 0x30,
    PONG            = 0x31
};

#pragma pack(push, 1)
struct PacketHeader {
    uint16_t magic;      // 0x5647
    uint8_t  msg_type;   // MessageType
    uint8_t  state;      // SecurityState
    uint32_t payload_len;// Length of subsequent data
};

struct PinUnlockResponse {
    uint8_t success;     // 1 = Unlock Succeeded, 0 = Failed
    char message[64];    // Descriptive status message
};
#pragma pack(pop)

} // namespace vg
