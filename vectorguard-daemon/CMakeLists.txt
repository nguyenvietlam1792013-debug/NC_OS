cmake_minimum_required(VERSION 3.16)
project(vectorguard-daemon VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Compiler flags for hardened security daemon
add_compile_options(-Wall -Wextra -Wpedantic -O2 -fstack-protector-strong -D_FORTIFY_SOURCE=2)

find_package(OpenSSL REQUIRED)
find_package(Threads REQUIRED)

include_directories(include ${OPENSSL_INCLUDE_DIR})

set(SOURCES
    src/main.cpp
    src/vg_daemon.cpp
    src/vg_fanotify.cpp
)

add_executable(nc-vectorguard ${SOURCES})

target_link_libraries(nc-vectorguard
    PRIVATE
    OpenSSL::Crypto
    Threads::Threads
)

install(TARGETS nc-vectorguard DESTINATION bin)
