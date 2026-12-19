"""Operator commands: SQLite backup, admin password reset, public-demo reset.

Usage (locally or in a Render shell, from the app directory):
    python3 -m app.manage backup [--db PATH] [--dest DIR] [--keep N]
    python3 -m app.manage set-admin-password EMAIL      (reads the password from stdin)
    python3 -m app.manage reset-demo [--db PATH]        (public demo servers only)
"""

from __future__ import annotations

import argparse
import getpass
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import sys

from app import config
from app.db import get_connection, init_db, reset_demo_data
from app.security import hash_password


def backup_sqlite(db_path: str | Path, dest_dir: str | Path, keep: int = 14) -> Path:
    """Write a consistent online copy of the SQLite DB (safe while the app runs).

    Uses SQLite's backup API, so WAL contents are included and no lock is held for
    long. Keeps the newest ``keep`` backups in dest_dir and deletes older ones.
    """
    src_path = Path(db_path)
    if not src_path.is_file():
        raise FileNotFoundError(f"Database not found: {src_path}")
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = dest / f"devismtl-{stamp}.db"

    src = sqlite3.connect(str(src_path))
    try:
        dst = sqlite3.connect(str(target))
        try:
            src.backup(dst)
            ok = dst.execute("PRAGMA integrity_check").fetchone()[0]
        finally:
            dst.close()
    finally:
        src.close()
    if ok != "ok":
        target.unlink(missing_ok=True)
        raise RuntimeError(f"Backup failed integrity check: {ok}")
    target.chmod(0o600)

    if keep > 0:
        backups = sorted(dest.glob("devismtl-*.db"))
        for old in backups[:-keep]:
            old.unlink(missing_ok=True)
    return target


def set_admin_password(db_path: str | Path, email: str, password: str) -> bool:
    """Set (or create) an admin's password and revoke their sessions. Enforces strength."""
    problem = config.admin_password_problem(password)
    if problem:
        raise ValueError(problem.replace("DEVISMTL_ADMIN_PASSWORD", "Password"))
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        email_norm = email.strip().lower()
        row = conn.execute("SELECT id FROM users WHERE email = ?", (email_norm,)).fetchone()
        if row is None:
            conn.execute(
                "INSERT INTO users (email, name, password_hash, role, created_at) "
                "VALUES (?, ?, ?, 'admin', ?)",
                (email_norm, "Équipe DevisMTL", hash_password(password),
                 datetime.now(timezone.utc).isoformat()),
            )
            created = True
        else:
            conn.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?",
                (hash_password(password), row["id"]),
            )
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (row["id"],))
            created = False
        conn.commit()
    finally:
        conn.close()
    return created


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python3 -m app.manage", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_backup = sub.add_parser("backup", help="Online backup of the SQLite database.")
    p_backup.add_argument("--db", default=config.DEVISMTL_DB)
    p_backup.add_argument("--dest", default=None, help="Default: <db dir>/backups")
    p_backup.add_argument("--keep", type=int, default=14)

    p_pw = sub.add_parser("set-admin-password", help="Set an admin password (read from stdin).")
    p_pw.add_argument("email")
    p_pw.add_argument("--db", default=config.DEVISMTL_DB)

    p_reset = sub.add_parser("reset-demo", help="Wipe and re-seed demo data (public demo only).")
    p_reset.add_argument("--db", default=config.DEVISMTL_DB)

    args = parser.parse_args(argv)

    if args.cmd == "backup":
        dest = args.dest or str(Path(args.db).parent / "backups")
        target = backup_sqlite(args.db, dest, keep=args.keep)
        print(f"Backup written: {target}")
        return 0

    if args.cmd == "set-admin-password":
        if sys.stdin.isatty():
            password = getpass.getpass("New admin password: ")
        else:
            password = sys.stdin.readline().rstrip("\n")
        try:
            created = set_admin_password(args.db, args.email, password)
        except ValueError as exc:
            print(f"Refused: {exc}", file=sys.stderr)
            return 2
        print(("Created admin " if created else "Updated password for ") + args.email.strip().lower())
        return 0

    if args.cmd == "reset-demo":
        if not (config.is_demo_mode() and config.is_public_demo()):
            print(
                "Refused: reset-demo deletes all data and only runs with "
                "DEVISMTL_DEMO_MODE=true and DEVISMTL_PUBLIC_DEMO=true.",
                file=sys.stderr,
            )
            return 2
        reset_demo_data(args.db)
        print("Demo data reset.")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
