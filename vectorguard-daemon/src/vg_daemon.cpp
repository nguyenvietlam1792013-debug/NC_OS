#include "vg_daemon.hpp"
#include <iostream>
#include <cstring>
#include <sstream>
#include <iomanip>
#include <algorithm>
#include <openssl/sha.h>

#if defined(__linux__) || defined(__APPLE__)
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>
#endif

namespace vg {

static std::string calculate_sha256(const std::string& input) {
    unsigned char hash[SHA256_DIGEST_LENGTH];
    SHA256(reinterpret_cast<const unsigned char*>(input.data()), input.size(), hash);
    std::ostringstream ss;
    for (int i = 0; i < SHA256_DIGEST_LENGTH; ++i) {
        ss << std::hex << std::setw(2) << std::setfill('0') << static_cast<int>(hash[i]);
    }
    return ss.str();
}

VectorGuardDaemon::VectorGuardDaemon(std::string socket_path)
    : m_socket_path(std::move(socket_path)),
      m_master_pin_hash(calculate_sha256("1337")) // Default Master PIN is 1337
{
}

VectorGuardDaemon::~VectorGuardDaemon() {
    stop();
}

bool VectorGuardDaemon::verify_master_pin(const std::string& pin) {
    std::string candidate_hash = calculate_sha256(pin);
    return candidate_hash == m_master_pin_hash;
}

bool VectorGuardDaemon::initialize() {
#if defined(__linux__) || defined(__APPLE__)
    ::unlink(m_socket_path.c_str());

    m_server_fd = ::socket(AF_UNIX, SOCK_STREAM, 0);
    if (m_server_fd < 0) {
        std::cerr << "[VectorGuard] Failed to create UNIX domain socket." << std::endl;
        return false;
    }

    struct sockaddr_un addr;
    std::memset(&addr, 0, sizeof(addr));
    addr.sun_family = AF_UNIX;
    std::strncpy(addr.sun_path, m_socket_path.c_str(), sizeof(addr.sun_path) - 1);

    if (::bind(m_server_fd, reinterpret_cast<struct sockaddr*>(&addr), sizeof(addr)) < 0) {
        std::cerr << "[VectorGuard] Failed to bind UNIX domain socket: " << m_socket_path << std::endl;
        ::close(m_server_fd);
        m_server_fd = -1;
        return false;
    }

    if (::listen(m_server_fd, 5) < 0) {
        std::cerr << "[VectorGuard] Failed to listen on socket." << std::endl;
        return false;
    }

    std::cout << "[VectorGuard] IPC Socket ready at: " << m_socket_path << std::endl;
    return true;
#else
    std::cout << "[VectorGuard] Mocking socket initialization on non-POSIX OS: " << m_socket_path << std::endl;
    return true;
#endif
}

void VectorGuardDaemon::run() {
    m_running = true;
    m_listener = std::thread(&VectorGuardDaemon::listener_thread, this);
}

void VectorGuardDaemon::stop() {
    if (!m_running) return;
    m_running = false;

#if defined(__linux__) || defined(__APPLE__)
    if (m_server_fd >= 0) {
        ::close(m_server_fd);
        m_server_fd = -1;
    }
    ::unlink(m_socket_path.c_str());
#endif

    if (m_listener.joinable()) {
        m_listener.join();
    }
}

void VectorGuardDaemon::broadcast_state(SecurityState state, const std::string& reason) {
    PacketHeader hdr;
    hdr.magic = PROTOCOL_MAGIC;
    hdr.msg_type = static_cast<uint8_t>(MessageType::STATE_EVENT);
    hdr.state = static_cast<uint8_t>(state);
    hdr.payload_len = static_cast<uint32_t>(reason.size());

    std::lock_guard<std::mutex> lock(m_clients_mutex);
#if defined(__linux__) || defined(__APPLE__)
    for (auto it = m_client_fds.begin(); it != m_client_fds.end();) {
        int fd = *it;
        ssize_t sent1 = ::send(fd, &hdr, sizeof(hdr), MSG_NOSIGNAL);
        ssize_t sent2 = 0;
        if (hdr.payload_len > 0) {
            sent2 = ::send(fd, reason.data(), reason.size(), MSG_NOSIGNAL);
        }
        if (sent1 < 0 || (hdr.payload_len > 0 && sent2 < 0)) {
            ::close(fd);
            it = m_client_fds.erase(it);
        } else {
            ++it;
        }
    }
#endif
    std::cout << "[VectorGuard] Broadcast State -> " << static_cast<int>(state) 
              << " (" << reason << ")" << std::endl;
}

void VectorGuardDaemon::set_state(SecurityState state, const std::string& reason) {
    m_current_state = state;
    broadcast_state(state, reason);
}

void VectorGuardDaemon::listener_thread() {
#if defined(__linux__) || defined(__APPLE__)
    while (m_running) {
        struct sockaddr_un client_addr;
        socklen_t client_len = sizeof(client_addr);
        int client_fd = ::accept(m_server_fd, reinterpret_cast<struct sockaddr*>(&client_addr), &client_len);
        if (client_fd < 0) {
            if (!m_running) break;
            continue;
        }

        {
            std::lock_guard<std::mutex> lock(m_clients_mutex);
            m_client_fds.push_back(client_fd);
        }

        // Send current state immediately on connect
        PacketHeader hdr;
        hdr.magic = PROTOCOL_MAGIC;
        hdr.msg_type = static_cast<uint8_t>(MessageType::STATE_EVENT);
        hdr.state = static_cast<uint8_t>(m_current_state.load());
        std::string initial_msg = "Client Connected to VectorGuard Core 3";
        hdr.payload_len = static_cast<uint32_t>(initial_msg.size());
        ::send(client_fd, &hdr, sizeof(hdr), MSG_NOSIGNAL);
        ::send(client_fd, initial_msg.data(), initial_msg.size(), MSG_NOSIGNAL);

        // Spawn client handler
        std::thread([this, client_fd]() {
            handle_client(client_fd);
        }).detach();
    }
#endif
}

void VectorGuardDaemon::handle_client(int client_fd) {
#if defined(__linux__) || defined(__APPLE__)
    while (m_running) {
        PacketHeader hdr;
        ssize_t n = ::recv(client_fd, &hdr, sizeof(hdr), MSG_WAITALL);
        if (n <= 0) break;

        if (hdr.magic != PROTOCOL_MAGIC) {
            std::cerr << "[VectorGuard] Invalid packet magic received." << std::endl;
            break;
        }

        if (hdr.msg_type == static_cast<uint8_t>(MessageType::PIN_UNLOCK_REQ)) {
            std::string submitted_pin(hdr.payload_len, '\0');
            if (hdr.payload_len > 0) {
                ::recv(client_fd, &submitted_pin[0], hdr.payload_len, MSG_WAITALL);
            }

            bool valid = verify_master_pin(submitted_pin);
            PacketHeader resp_hdr;
            resp_hdr.magic = PROTOCOL_MAGIC;
            resp_hdr.msg_type = static_cast<uint8_t>(MessageType::PIN_UNLOCK_RESP);
            resp_hdr.state = static_cast<uint8_t>(valid ? SecurityState::NORMAL : SecurityState::RED);

            PinUnlockResponse resp_body;
            resp_body.success = valid ? 1 : 0;
            std::string msg = valid ? "AUTHENTICATION SUCCESSFUL: LOCKDOWN LIFTED" : "INVALID PIN: ACCESS DENIED";
            std::strncpy(resp_body.message, msg.c_str(), sizeof(resp_body.message) - 1);
            resp_hdr.payload_len = sizeof(resp_body);

            ::send(client_fd, &resp_hdr, sizeof(resp_hdr), MSG_NOSIGNAL);
            ::send(client_fd, &resp_body, sizeof(resp_body), MSG_NOSIGNAL);

            if (valid) {
                set_state(SecurityState::NORMAL, "Master PIN authenticated via UDS");
            }
        }
    }
    ::close(client_fd);
#endif
}

} // namespace vg
