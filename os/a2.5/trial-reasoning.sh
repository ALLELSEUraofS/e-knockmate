#!/bin/bash
set -Eeuo pipefail

cd "$(dirname "$0")"

IMG="$PWD/a25-reasoning-trial.img"

test -f "$IMG"
test ! -L "$IMG"

if test -r /dev/kvm && test -w /dev/kvm; then
    ACCEL=kvm
    CPU=host
else
    ACCEL=tcg
    CPU=max
fi

exec qemu-system-x86_64 \
    -machine q35 \
    -accel "$ACCEL" \
    -cpu "$CPU" \
    -m 512 \
    -smp 1 \
    -no-reboot \
    -display gtk \
    -vga std \
    -serial none \
    -monitor none \
    -nic none \
    -snapshot \
    -device qemu-xhci \
    -drive "if=none,id=u,format=raw,file=$IMG" \
    -device usb-storage,drive=u,bootindex=1
