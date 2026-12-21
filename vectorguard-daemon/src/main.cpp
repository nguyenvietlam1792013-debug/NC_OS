#include "vg_daemon.hpp"
#include "vg_fanotify.hpp"
#include <atomic>
#include <chrono>
#include <csignal>
#include <iostream>
#include <memory>
#include <string>
#include <thread>

#if defined(__linux__)
#include <sched.h>
#include <unistd.h>
#endif

static std::atomic<bool> g_running{true};
static volatile std::sig_atomic_t g_last_signal = 0;

void signal_handler(int sig) {
    g_last_signal = sig;
    g_running.store(false, std::memory_order_relaxed);
}

int main(int argc, char* argv[]) {
    std::cout << "=========================================================\n";
    std::cout << " NC OS VectorGuard Core Security Subsystem v1.0.0       \n";
    std::cout << " Target: Raspberry Pi 5 8GB / QEMU x86_64               \n";
    std::cout << " Architecture: CPU Core 3 Dedicated Security Enclave   \n";
    std::cout << "=========================================================\n";

    // Set affinity to Core 3 if running on Linux
#if defined(__linux__)
    cpu_set_t cpuset;
    CPU_ZERO(&cpuset);
    CPU_SET(3, &cpuset); // Pin to Core 3
    if (sched_setaffinity(0, sizeof(cpu_set_t), &cpuset) == 0) {
        std::cout << "[VectorGuard] Successfully pinned daemon to CPU Core 3." << std::endl;
    } else {
        std::cerr << "[VectorGuard] Warning: Failed to set CPU affinity to Core 3 (isolcpus)." << std::endl;
    }
#endif

    std::signal(SIGINT, signal_handler);
    std::signal(SIGTERM, signal_handler);

    std::string sock_path = "/tmp/vectorguard.sock";
    bool daemon_mode = false;
    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--socket" && i + 1 < argc) {
            sock_path = argv[++i];
        } else if (arg == "--daemon") {
            daemon_mode = true;
        }
    }
    (void)daemon_mode;

    auto daemon = std::make_unique<vg::VectorGuardDaemon>(sock_path);
    if (!daemon->initialize()) {
        std::cerr << "[VectorGuard] Fatal: Initialization failed." << std::endl;
        return 1;
    }

    vg::FanotifyMonitor fanotify;
    fanotify.init();
    fanotify.start_monitoring();

    daemon->run();
    std::cout << "[VectorGuard] Security Engine is ACTIVE and guarding NC OS." << std::endl;

    while (g_running.load(std::memory_order_relaxed)) {
        std::this_thread::sleep_for(std::chrono::milliseconds(200));
    }

    std::cout << "\n[VectorGuard] Signal " << g_last_signal
              << " received. Initiating graceful shutdown..." << std::endl;
    fanotify.stop();
    daemon->stop();

    return 0;
}
