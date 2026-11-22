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

echo "=== Building NC OS for QEMU x86_64 ==="
make -C "$BR_DIR" BR2_EXTERNAL="$BR2_EXT" O="$OUTPUT_DIR" ncos_qemu_defconfig
make -C "$OUTPUT_DIR" -j"$(nproc)"

echo "=== Build Complete ==="
echo "Artifacts located in: $OUTPUT_DIR/images/"
echo "Run with QEMU: qemu-system-x86_64 -M pc -kernel $OUTPUT_DIR/images/bzImage -drive file=$OUTPUT_DIR/images/rootfs.ext2,if=virtio,format=raw -append 'root=/dev/vda console=ttyS0 isolcpus=3' -net nic,model=virtio -net user -smp 4 -m 2048"
