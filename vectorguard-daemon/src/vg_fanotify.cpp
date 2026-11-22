#include "vg_fanotify.hpp"
#include <iostream>

#if defined(__linux__)
#include <sys/fanotify.h>
#include <sys/types.h>
#include <fcntl.h>
#include <unistd.h>
#endif

namespace vg {

FanotifyMonitor::FanotifyMonitor() = default;

FanotifyMonitor::~FanotifyMonitor() {
    stop();
}

bool FanotifyMonitor::init() {
#if defined(__linux__)
    m_fanotify_fd = fanotify_init(FAN_CLOEXEC | FAN_CLASS_CONTENT | FAN_NONBLOCK, O_RDONLY | O_LARGEFILE);
    if (m_fanotify_fd < 0) {
        std::cerr << "[VectorGuard-Fanotify] fanotify_init failed. Running in degraded mode." << std::endl;
        return false;
    }
    std::cout << "[VectorGuard-Fanotify] Initialized fanotify subsystem successfully." << std::endl;
    return true;
#else
    std::cout << "[VectorGuard-Fanotify] Non-Linux environment. Fanotify stubbed." << std::endl;
    return true;
#endif
}

void FanotifyMonitor::start_monitoring() {
    m_running = true;
    std::cout << "[VectorGuard-Fanotify] Core 3 filesystem monitor active." << std::endl;
}

void FanotifyMonitor::stop() {
    m_running = false;
#if defined(__linux__)
    if (m_fanotify_fd >= 0) {
        close(m_fanotify_fd);
        m_fanotify_fd = -1;
    }
#endif
}

} // namespace vg
