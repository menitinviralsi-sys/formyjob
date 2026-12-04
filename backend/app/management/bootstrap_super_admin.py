from __future__ import annotations

import os
import sys

from app.db.session import SessionLocal
from app.services.authentication import BootstrapError, bootstrap_super_admin


def main() -> int:
    email = os.getenv("TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL")
    password = os.getenv("TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD")
    if not email or not password:
        print(
            "Bootstrap requires TUNTAS_BOOTSTRAP_SUPER_ADMIN_EMAIL "
            "and TUNTAS_BOOTSTRAP_SUPER_ADMIN_PASSWORD",
            file=sys.stderr,
        )
        return 2
    try:
        bootstrap_super_admin(
            lambda: SessionLocal(),
            email=email,
            password=password,
        )
    except (BootstrapError, ValueError) as exc:
        print(f"Bootstrap rejected: {exc}", file=sys.stderr)
        return 1
    print("SUPER_ADMIN bootstrap completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
