#!/usr/bin/env python3

import getpass
import os
import re
import subprocess
import sys
from pathlib import Path

os.umask(0o077)

if len(sys.argv) != 2:
    sys.exit("Usage: create-auth.py NEW_AUTH_DIRECTORY")

dest = Path(sys.argv[1]).expanduser().resolve()
source = Path(__file__).resolve().parent.parent

if dest == source or source in dest.parents:
    sys.exit("Authentication must be outside source tree")

if dest.exists():
    sys.exit("Authentication directory already exists")

if not sys.stdin.isatty():
    sys.exit("Interactive terminal required")

def create_hash(account):
    while True:
        password = getpass.getpass(
            f"{account} password: "
        )
        confirm = getpass.getpass(
            f"{account} confirm: "
        )

        if password != confirm:
            print("Passwords differ")
            continue

        if len(password) < 12:
            print("Minimum 12 characters")
            continue

        if "\n" in password or "\x00" in password:
            print("Invalid password characters")
            continue

        result = subprocess.run(
            ["openssl", "passwd", "-6", "-stdin"],
            input=(password + "\n").encode(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        ).stdout.decode().strip()

        del password, confirm

        if not re.fullmatch(
            r"\$6\$[./0-9A-Za-z]{1,16}\$"
            r"[./0-9A-Za-z]{86}",
            result
        ):
            sys.exit("Invalid generated hash")

        return result

hashes = {}

for account in ("root", "allelse"):
    hashes[account] = create_hash(account)

dest.mkdir(mode=0o700)

for account, value in hashes.items():
    p = dest / (account + ".hash")

    with p.open("x") as f:
        f.write(value + "\n")

    p.chmod(0o600)

print("Authentication files created")
print("Directory:", dest)
print("No password hashes displayed")
