"""CLI entry point for the DevisMTL server."""

from __future__ import annotations

import argparse
import os
import signal
import sys
import threading
from types import FrameType

from app import config
from app.followups import FollowUpWorker
from app.server import create_app_server


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the DevisMTL server.")
    parser.add_argument(
        "--host",
        default=config.DEVISMTL_HOST,
        help=f"Bind host (default: {config.DEVISMTL_HOST})",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=config.DEVISMTL_PORT,
        help=f"Bind port (default: {config.DEVISMTL_PORT})",
    )
    parser.add_argument(
        "--db",
        default=config.DEVISMTL_DB,
        help=f"SQLite database path (default: {config.DEVISMTL_DB})",
    )
    parser.add_argument(
        "--no-worker",
        action="store_true",
        help="Disable background FollowUpWorker thread.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    server = create_app_server(
        host=args.host,
        port=args.port,
        db_path=args.db,
        seed=True,
    )

    worker: FollowUpWorker | None = None
    if not args.no_worker:
        worker = FollowUpWorker(server.db_path, interval_seconds=30.0)
        worker.start()

    def _request_shutdown(signum: int, _frame: FrameType | None) -> None:
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGINT, _request_shutdown)
    signal.signal(signal.SIGTERM, _request_shutdown)

    bound_host, bound_port = server.server_address[:2]
    if bound_host not in ("127.0.0.1", "localhost", "::1"):
        if server.secret_key == config._DEFAULT_DEV_SECRET:
            print(
                "[DevisMTL WARNING] Using default development secret key on non-loopback host. "
                "Set DEVISMTL_SECRET_KEY in production.",
                file=sys.stderr,
            )
        if config.is_demo_mode():
            print(
                "[DevisMTL WARNING] DEVISMTL_DEMO_MODE is enabled on non-loopback host "
                "(exposes demo credentials and instant activation). Set DEVISMTL_DEMO_MODE=false in production.",
                file=sys.stderr,
            )
        if not os.environ.get("DEVISMTL_ADMIN_PASSWORD"):
            print(
                "[DevisMTL WARNING] DEVISMTL_ADMIN_PASSWORD is not set; using default demo password.",
                file=sys.stderr,
            )
    print(f"DevisMTL listening on http://{bound_host}:{bound_port} (db: {server.db_path})")
    sys.stdout.flush()

    try:
        server.serve_forever()
    finally:
        if worker is not None:
            worker.stop()
        server.server_close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
