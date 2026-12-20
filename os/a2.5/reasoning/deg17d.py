#!/usr/bin/env python3

import os
import socket
import struct
import json

from semantic_board import locate, word

ADDRESS = "\0enok.deg17"
ALLOWED = {0, 1000, 1001, 1101, 1116, 1117}

if os.getuid() != 1117 or os.getgid() != 1117:
    raise SystemExit("DEG17 identity required")

os.umask(0o077)

def dispatch(request, caller):
    if request == "ping":
        return {"status": "pong"}

    if request == "status":
        return {
            "name": "DEG17",
            "uid": os.getuid(),
            "caller": caller,
            "engine": "independent-reasoning",
            "model": "off",
            "status": "ready"
        }

    if request.startswith("locate "):
        return {"positions": locate(request[7:])}

    if request.startswith("word "):
        y, x = map(int, request[5:].split())
        return {"word": word((y, x))}

    return {"error": "unsupported request"}

with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as server:
    server.bind(ADDRESS)
    server.listen(4)

    while True:
        conn, _ = server.accept()

        with conn:
            conn.settimeout(1)

            try:
                _, uid, _ = struct.unpack(
                    "3i",
                    conn.getsockopt(
                        socket.SOL_SOCKET,
                        socket.SO_PEERCRED,
                        struct.calcsize("3i")
                    )
                )

                if uid not in ALLOWED:
                    continue

                data, _, flags, _ = conn.recvmsg(1024)

                if flags & socket.MSG_TRUNC:
                    continue

                result = dispatch(data.decode("utf-8"), uid)

                conn.send(json.dumps(
                    result, ensure_ascii=False
                ).encode("utf-8"))

            except (OSError, ValueError, TypeError):
                continue
