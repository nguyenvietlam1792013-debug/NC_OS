#include "vg_daemon.hpp"
#include "vg_fanotify.hpp"
#include <iostream>
#include <csignal>
#include <chrono>

#if defined(__linux__)
#include <sched.h>
#include <unistd.h>
#endif

static std::unique_ptr<vg::VectorGuardDaemon> g_daemon;

void signal_handler(int sig) {
    std::cout << "\n[VectorGuard] Signal " << sig << " received. Initiating graceful shutdown..." << std::endl;
    if (g_daemon) {
        g_daemon->stop();
    }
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
    for (int i = 1; i < argc; ++i) {
        if (std::string(argv[i]) == "--socket" && i + 1 < argc) {
            sock_path = argv[++i];
        }
    }

    g_daemon = std::make_unique<vg::VectorGuardDaemon>(sock_path);
    if (!g_daemon->initialize()) {
        std::cerr << "[VectorGuard] Fatal: Initialization failed." << std::endl;
        return 1;
    }

    vg::FanotifyMonitor fanotify;
    fanotify.init();
    fanotify.start_monitoring();

    g_daemon->run();
    std::cout << "[VectorGuard] Security Engine is ACTIVE and guarding NC OS." << std::endl;

    while (true) {
        std::this_thread::sleep_for(std::chrono::seconds(1));
    }

    return 0;
}
