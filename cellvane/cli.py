# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import argparse
import os

from cellvane.http_base import run_server
from cellvane.server import create_handler


def main() -> int:
    parser = argparse.ArgumentParser(prog="cellvane")
    sub = parser.add_subparsers(dest="cmd")
    sp = sub.add_parser("serve")
    sp.add_argument("--host", default=os.environ.get("CELLVANE_HOST", "127.0.0.1"))
    sp.add_argument("--port", type=int, default=int(os.environ.get("CELLVANE_PORT", "8801")))
    args = parser.parse_args()
    if args.cmd in (None, "serve"):
        host = getattr(args, "host", "127.0.0.1")
        port = getattr(args, "port", 8801)
        print(f"cellvane v0.2.2 listening on http://{host}:{port}", flush=True)
        run_server(host, port, create_handler())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
