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

echo "=== Building NC OS for Raspberry Pi 5 8GB (aarch64) ==="
make -C "$BR_DIR" BR2_EXTERNAL="$BR2_EXT" O="$OUTPUT_DIR" ncos_rpi5_defconfig
make -C "$OUTPUT_DIR" -j"$(nproc)"

echo "=== Build Complete ==="
echo "SD Card Image generated at: $OUTPUT_DIR/images/sdcard.img"
echo "Flash to microSD card with: sudo dd if=$OUTPUT_DIR/images/sdcard.img of=/dev/sdX bs=4M status=progress conv=fsync"
