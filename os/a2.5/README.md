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

## A2.5-R3 Independent Reasoning

See DESIGN_PHILOSOPHY.md, AGENTS.md, ARCHITECTURE.md, CURRENT_STATUS.md, CHANGELOG.md and reasoning/README.md.

Prepare original dependencies and reasoning-inputs.lock packages. Build as an ordinary user:

    env -u ENOK_AUTH_DIR -u ENOK_OUT_DIR python3 build-reasoning.py

Public authentication remains locked; Guest access is available. For a public image, use an external mode-700 output directory with ENOK_OUT_DIR set consistently for build and image creation.

### Disposable local demonstration

Password: `hogehoge`. Never use on a production or network-exposed system. These commands intentionally refuse existing directories.

    (
    set -eu
    umask 077
    AUTH="$HOME/eknock-demo-auth"
    mkdir -m 700 "$AUTH"
    for user in root allelse; do
        printf '%s\n' hogehoge | openssl passwd -6 -stdin > "$AUTH/$user.hash"
        chmod 600 "$AUTH/$user.hash"
    done
    )

    (
    set -eu
    umask 077
    export ENOK_AUTH_DIR="$HOME/eknock-demo-auth"
    export ENOK_OUT_DIR="$HOME/eknock-demo-output"
    mkdir -m 700 "$ENOK_OUT_DIR"
    python3 build-reasoning.py
    python3 image.py --serial --mib 512 a25-demo.img
    )

Never commit authentication files, private initrd files or private disk images.

Inside the guest: `catn status`, `catn ping`, `d17ctl status`, `d17ctl ping`. Authorized administrators may use `sudo d17-service start` and `sudo d17-service stop`.

Every participant is the sovereign of their own domain and an equal diplomatic counterpart. Equality does not imply identical OS permissions.

Hello, other mates!
