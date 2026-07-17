#!/usr/bin/env python3
"""Add (or update) a trusted login. Passwords are stored as bcrypt hashes.

Usage (from repo root, with the api venv):
    apps/api/.venv/bin/python scripts/create_user.py alice@example.com
    # prompts for a password, or pass it:
    apps/api/.venv/bin/python scripts/create_user.py alice@example.com --password s3cret
"""
import argparse
import asyncio
import getpass
import sys
from pathlib import Path

API_ROOT = Path(__file__).resolve().parents[1] / "apps" / "api"
sys.path.insert(0, str(API_ROOT))

from app.core.security import hash_password  # noqa: E402
from app.db.session import get_sessionmaker, init_db  # noqa: E402
from app.services.auth import create_user, get_user_by_email  # noqa: E402


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("email")
    parser.add_argument("--password", help="If omitted, you will be prompted.")
    args = parser.parse_args()

    password = args.password or getpass.getpass("Password: ")
    if not password:
        print("Empty password, aborting.")
        return

    await init_db()
    async with get_sessionmaker()() as session:
        existing = await get_user_by_email(session, args.email)
        if existing:
            existing.password_hash = hash_password(password)
            await session.commit()
            print(f"Updated password for {args.email}")
        else:
            await create_user(session, args.email, password)
            print(f"Created user {args.email}")


if __name__ == "__main__":
    asyncio.run(main())
