#!/usr/bin/env python3

import socket
import struct
import sys

try:
    with socket.socket(
        socket.AF_UNIX, socket.SOCK_SEQPACKET
    ) as client:

        client.settimeout(3)
        client.connect("\0enok.deg17")

        _, uid, _ = struct.unpack(
            "3i",
            client.getsockopt(
                socket.SOL_SOCKET,
                socket.SO_PEERCRED,
                struct.calcsize("3i")
            )
        )

        if uid != 1117:
            raise PermissionError("Unexpected service UID")

        request = " ".join(sys.argv[1:]) or "status"
        client.send(request.encode("utf-8"))

        data = client.recv(4096)
        if not data:
            raise PermissionError("Request denied")

        print(data.decode("utf-8"))

except (OSError, ValueError) as exc:
    print("DEG17:", exc, file=sys.stderr)
    sys.exit(1)
