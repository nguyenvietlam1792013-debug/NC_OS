#pragma once

#include <string>

namespace vg {

class FanotifyMonitor {
public:
    FanotifyMonitor();
    ~FanotifyMonitor();

    bool init();
    void start_monitoring();
    void stop();

private:
    int m_fanotify_fd{-1};
    bool m_running{false};
};

} // namespace vg
