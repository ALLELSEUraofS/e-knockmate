#!/bin/bash
set -Eeuo pipefail
umask 077

cd "$(dirname "$0")/.."
SOURCE="$PWD"

if [ "$(id -u)" -eq 0 ]; then
    echo "Do not run this script as root"
    exit 1
fi

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 VERIFIED_SOURCE_ARCHIVE"
    exit 1
fi

ARCHIVE=$(realpath "$1")

EXPECTED=4a38a1ab3adb1199257edc2a7c4a2bd714665eb605b04368843b06dada2cfcfb

printf '%s  %s\n' "$EXPECTED" "$ARCHIVE" |
    sha256sum -c -

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

tar -xzf "$ARCHIVE" -C "$WORK"

cd "$WORK/sudo-1.9.17p2"

CC=gcc \
CFLAGS='-g -O2 -fvisibility=hidden' \
CPPFLAGS='-DZLIB_CONST -D_FORTIFY_SOURCE=2' \
LDFLAGS='-Wl,--no-undefined -Wl,--enable-new-dtags' \
./configure \
    --prefix=/usr \
    --sysconfdir=/etc \
    --libexecdir=/usr/libexec \
    --without-pam \
    --without-ldap \
    --without-selinux \
    --without-apparmor \
    --without-linux-audit \
    --disable-openssl \
    --disable-python \
    --disable-nls \
    --disable-log-server \
    --disable-log-client \
    --with-logging=file \
    --with-logpath=/var/log/sudo.log \
    --with-rundir=/run/sudo

make -j1
make DESTDIR="$WORK/stage" install

CANDIDATE="$SOURCE/sudo-runtime-candidate"

if [ -e "$CANDIDATE" ] || [ -L "$CANDIDATE" ]; then
    echo "Candidate directory already exists"
    exit 1
fi

mkdir -m 700 "$CANDIDATE"

while read -r hash file; do
    file=${file#./}

    install -D -m 700 \
        "$WORK/stage/$file" \
        "$CANDIDATE/$file"
done < "$SOURCE/sudo-runtime.lock"

ln -s libsudo_util.so.0.0.0 \
    "$CANDIDATE/usr/libexec/sudo/libsudo_util.so.0"

cd "$CANDIDATE"

if sha256sum -c "$SOURCE/sudo-runtime.lock"; then
    echo "Byte-identical rebuild: PASS"
else
    echo "Byte-identical rebuild: NOT MATCHED"
    echo "Candidate retained for inspection"
    exit 2
fi

echo "Candidate generated"
echo "Existing runtime not modified"
