"""CLI entry point for the DevisMTL server."""

from __future__ import annotations

import argparse
import signal
import sys
import threading
from types import FrameType

from app import config
from app.db import find_users_with_password, reset_demo_data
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


def _fail(errors: list[str]) -> int:
    print("[DevisMTL] Refusing to start: configuration is not safe.", file=sys.stderr)
    for err in errors:
        print(f"  - {err}", file=sys.stderr)
    print(
        "See .env.example and docs/TECHNICAL.md (Production checklist). "
        "For a local trial, leave DEVISMTL_DEMO_MODE unset (demo mode is the default).",
        file=sys.stderr,
    )
    return 2


class DemoResetWorker:
    """Periodically wipes and re-seeds a public demo database."""

    def __init__(self, db_path: str, interval_seconds: float) -> None:
        self.db_path = db_path
        self.interval_seconds = interval_seconds
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="DevisMTLDemoReset", daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def _run(self) -> None:
        while not self._stop.wait(self.interval_seconds):
            try:
                reset_demo_data(self.db_path)
                print("[DevisMTL] Public demo data reset.", file=sys.stderr)
            except Exception as exc:  # keep serving even if one reset fails
                print(f"[DevisMTL] Demo reset failed: {type(exc).__name__}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    errors = config.validate_runtime_config()
    if errors:
        return _fail(errors)

    if config.is_public_demo():
        # Every boot of a public demo starts from clean demo data.
        reset_demo_data(args.db)

    server = create_app_server(
        host=args.host,
        port=args.port,
        db_path=args.db,
        seed=True,
    )

    if not config.is_demo_mode():
        weak = find_users_with_password(server.db_path, config.DEMO_ADMIN_PASSWORD)
        if weak:
            server.server_close()
            return _fail(
                [
                    f"Admin account(s) {', '.join(weak)} still use the public demo password. "
                    "Reset them (docs/TECHNICAL.md, 'Reset an admin password') before going live."
                ]
            )

    demo_reset: DemoResetWorker | None = None
    if config.is_public_demo() and config.demo_reset_minutes() > 0:
        demo_reset = DemoResetWorker(str(server.db_path), config.demo_reset_minutes() * 60)
        demo_reset.start()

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
        if config.is_demo_mode() and not config.is_public_demo():
            print(
                "[DevisMTL WARNING] DEVISMTL_DEMO_MODE is enabled on non-loopback host "
                "(exposes demo credentials and instant activation). Set DEVISMTL_DEMO_MODE=false "
                "in production, or DEVISMTL_PUBLIC_DEMO=true for a shared demo server.",
                file=sys.stderr,
            )
    mode = "public demo" if config.is_public_demo() else ("demo" if config.is_demo_mode() else "production")
    print(f"DevisMTL listening on http://{bound_host}:{bound_port} ({mode}, db: {server.db_path})")
    sys.stdout.flush()

    try:
        server.serve_forever()
    finally:
        if worker is not None:
            worker.stop()
        if demo_reset is not None:
            demo_reset.stop()
        server.server_close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
