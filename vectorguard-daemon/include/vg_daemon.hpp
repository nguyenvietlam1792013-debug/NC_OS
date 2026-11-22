#pragma once

#include "vg_protocol.hpp"
#include <string>
#include <vector>
#include <atomic>
#include <thread>
#include <mutex>

namespace vg {

class VectorGuardDaemon {
public:
    explicit VectorGuardDaemon(std::string socket_path = "/tmp/vectorguard.sock");
    ~VectorGuardDaemon();

    bool initialize();
    void run();
    void stop();

    void set_state(SecurityState state, const std::string& reason);
    SecurityState get_state() const { return m_current_state; }

    bool verify_master_pin(const std::string& pin);

private:
    void listener_thread();
    void broadcast_state(SecurityState state, const std::string& reason);
    void handle_client(int client_fd);

    std::string m_socket_path;
    std::atomic<bool> m_running{false};
    std::atomic<SecurityState> m_current_state{SecurityState::NORMAL};
    int m_server_fd{-1};

    std::mutex m_clients_mutex;
    std::vector<int> m_client_fds;
    std::thread m_listener;

    // Default Master PIN hash (SHA-256 for default "1337")
    std::string m_master_pin_hash;
};

} // namespace vg
