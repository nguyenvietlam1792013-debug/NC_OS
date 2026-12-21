#!/usr/bin/env bash
#
# NC OS QEMU GUI Launcher (WSLg / X11 / Headless configurable)
#

set -e

WORK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGES_DIR="$WORK_DIR/output/qemu_x86_64/images"
KERNEL="$IMAGES_DIR/bzImage"
ROOTFS="$IMAGES_DIR/rootfs.ext2"

if [ ! -f "$KERNEL" ]; then
    echo "[!] Kernel image not found: $KERNEL" >&2
    echo "    Run ./scripts/build_qemu.sh first." >&2
    exit 1
fi

if [ ! -f "$ROOTFS" ]; then
    echo "[!] Rootfs image not found: $ROOTFS" >&2
    echo "    Run ./scripts/build_qemu.sh first." >&2
    exit 1
fi

if ! command -v qemu-system-x86_64 >/dev/null 2>&1; then
    echo "[!] qemu-system-x86_64 not found. Run ./scripts/setup_env.sh or install qemu-system-x86." >&2
    exit 1
fi

if [ -z "${QEMU_DISPLAY_ARGS+x}" ]; then
    if [ -n "${DISPLAY:-}" ]; then
        QEMU_DISPLAY_ARGS="-display gtk"
    else
        QEMU_DISPLAY_ARGS="-display none"
    fi
fi

if [ -z "${QEMU_SERIAL_ARGS+x}" ]; then
    QEMU_SERIAL_ARGS="-serial mon:stdio"
fi

DISPLAY_ARGS=()
if [ -n "$QEMU_DISPLAY_ARGS" ]; then
    read -r -a DISPLAY_ARGS <<< "$QEMU_DISPLAY_ARGS"
fi

SERIAL_ARGS=()
if [ -n "$QEMU_SERIAL_ARGS" ]; then
    read -r -a SERIAL_ARGS <<< "$QEMU_SERIAL_ARGS"
fi

exec qemu-system-x86_64 \
    -M pc \
    -kernel "$KERNEL" \
    -drive "file=$ROOTFS,if=virtio,format=raw" \
    -append "root=/dev/vda rw console=ttyS0 isolcpus=3" \
    -m 2048M \
    -smp 4 \
    -vga std \
    -usb \
    -device usb-tablet \
    -net nic \
    -net user \
    "${DISPLAY_ARGS[@]}" \
    "${SERIAL_ARGS[@]}" \
    "$@"
