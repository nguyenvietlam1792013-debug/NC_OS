#!/usr/bin/env bash
#
# NC OS Build Environment Setup Script
# Configures Buildroot and external tree dependencies
#

set -e

echo "=== Setting up NC OS Buildroot Environment ==="

WORK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILDROOT_VERSION="2024.02.1"

# Required host dependencies
DEPS=(build-essential gcc g++ binutils patch bzip2 perl tar cpio unzip rsync file bc findutils libncurses-dev libssl-dev cmake python3 qemu-system-x86)

echo "[*] Workspace directory: $WORK_DIR"

if command -v apt-get >/dev/null 2>&1; then
    echo "[*] Checking and installing host dependencies via apt..."
    sudo apt-get update && sudo apt-get install -y "${DEPS[@]}"
fi

# Clone or verify buildroot source tree
if [ ! -d "$WORK_DIR/buildroot" ]; then
    echo "[*] Cloning Buildroot ($BUILDROOT_VERSION)..."
    git clone --depth 1 --branch "$BUILDROOT_VERSION" https://gitlab.com/buildroot.org/buildroot.git "$WORK_DIR/buildroot"
else
    echo "[*] Buildroot directory already present at $WORK_DIR/buildroot."
fi

echo "=== NC OS Environment Ready ==="
echo "To build for QEMU: ./scripts/build_qemu.sh"
echo "To build for Raspberry Pi 5: ./scripts/build_rpi5.sh"
