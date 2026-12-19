# e-Knockmate / Archive 2.5

An experimental lightweight Linux-based operating
environment for independent AI modules.

## Features

- x86_64 Linux kernel
- BusyBox-based minimal userspace
- Python 3.13 runtime
- US and Japanese JIS 106 keyboard layouts
- Persistent MATEHOME partition
- Independent resident communication service
- Guest isolation and resource limits
- On-demand AI runtime architecture
- External authentication configuration
- SHA256-locked dependencies

## Authentication

Public builds have all password authentication locked.

Guest sessions are available through the boot menu
without password authentication.

Private authentication files must be generated and
stored outside the source tree.

Never publish private authentication files,
private initrd files, or private disk images.

## Build

Prepare the dependencies listed in inputs.lock
and sudo-runtime.lock.

Generate keyboard maps:

    ./tools/create-keymaps.sh

Build without private authentication:

    env -u ENOK_AUTH_DIR -u ENOK_OUT_DIR python3 build.py

Create a USB disk image:

    python3 image.py --mib 512 a25-public.img

Do not run the build scripts as root.

## Status

Experimental source release candidate.

Basic OS boot and guest isolation have been tested
under QEMU.

The AI runtime is a separate component and is not
included in this minimal public image.

Independent clean-room reproduction and physical
hardware validation remain pending.

## Upstream components

See upstream/ for available license notices,
modification records and sudo build provenance.

## License

Original e-Knockmate A2.5 code:
GPL-3.0-or-later.

Third-party components retain their original licenses.
See LICENSE, LICENSES.md and upstream/.
