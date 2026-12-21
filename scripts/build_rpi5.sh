#!/usr/bin/env bash
#
# NC OS Build Script for Raspberry Pi 5 (8GB Edition)
#

set -e

WORK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BR_DIR="$WORK_DIR/buildroot"
BR2_EXT="$WORK_DIR/br2-external"
OUTPUT_DIR="$WORK_DIR/output/rpi5_aarch64"

if [ ! -d "$BR_DIR" ]; then
    echo "[!] Buildroot source tree not found. Running setup_env.sh..."
    "$WORK_DIR/scripts/setup_env.sh"
fi

mkdir -p "$OUTPUT_DIR"

# Buildroot forbids spaces/tabs/newlines in PATH (common on WSL from inherited /mnt/c entries).
case "$PATH" in
    *" "*|*"	"*|*$'\n'*)
        export PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
        echo "[*] Sanitized PATH to remove entries with spaces/control characters for Buildroot"
        ;;
esac

# Buildroot 2024.02.1 host packages require GCC <= 13 on newer Ubuntu hosts (e.g. GCC 15).
if command -v gcc >/dev/null 2>&1 && [ -x /usr/bin/gcc-13 ] && [ -x /usr/bin/g++-13 ]; then
    HOST_GCC_MAJOR="$(gcc -dumpversion | cut -d. -f1)"
    if [ "${HOST_GCC_MAJOR:-0}" -ge 14 ]; then
        HOST_TC_DIR="$OUTPUT_DIR/.host-toolchain"
        mkdir -p "$HOST_TC_DIR"
        ln -sf /usr/bin/gcc-13 "$HOST_TC_DIR/gcc"
        ln -sf /usr/bin/g++-13 "$HOST_TC_DIR/g++"
        ln -sf /usr/bin/gcc-13 "$HOST_TC_DIR/cc"
        ln -sf /usr/bin/g++-13 "$HOST_TC_DIR/c++"
        export PATH="$HOST_TC_DIR:$PATH"
        echo "[*] Host GCC $HOST_GCC_MAJOR detected; using gcc-13/g++-13 via $HOST_TC_DIR"
    fi
fi

echo "=== Building NC OS for Raspberry Pi 5 8GB (aarch64) ==="
make -C "$BR_DIR" BR2_EXTERNAL="$BR2_EXT" O="$OUTPUT_DIR" ncos_rpi5_defconfig
make -C "$OUTPUT_DIR" -j"$(nproc)"

echo "=== Build Complete ==="
echo "SD Card Image generated at: $OUTPUT_DIR/images/sdcard.img"
echo "Flash to microSD card with: sudo dd if=$OUTPUT_DIR/images/sdcard.img of=/dev/sdX bs=4M status=progress conv=fsync"
