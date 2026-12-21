#!/usr/bin/env bash
#
# NC OS Build Script for QEMU x86_64 Testbed
#

set -e

WORK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BR_DIR="$WORK_DIR/buildroot"
BR2_EXT="$WORK_DIR/br2-external"
OUTPUT_DIR="$WORK_DIR/output/qemu_x86_64"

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

echo "=== Building NC OS for QEMU x86_64 ==="
make -C "$BR_DIR" BR2_EXTERNAL="$BR2_EXT" O="$OUTPUT_DIR" ncos_qemu_defconfig
make -C "$OUTPUT_DIR" -j"$(nproc)"

echo "=== Build Complete ==="
echo "Artifacts located in: $OUTPUT_DIR/images/"
echo "Run with QEMU: qemu-system-x86_64 -M pc -kernel $OUTPUT_DIR/images/bzImage -drive file=$OUTPUT_DIR/images/rootfs.ext2,if=virtio,format=raw -append 'root=/dev/vda console=ttyS0 isolcpus=3' -net nic,model=virtio -net user -smp 4 -m 2048"
