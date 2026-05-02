import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import psycopg2


PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api)?key[_-]?here|changeme|change[_-]?me|todo|tbd|placeholder|example|test|sample|null|none|password)$",
    re.IGNORECASE,
)


def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'")
    if not s2:
        return True
    return bool(PLACEHOLDER_RE.match(s2))


def validate_postgres_dsn(dsn: str, timeout_sec: int = 5) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username:
            return False
        port = p.port or 5432
        dbname = (p.path or "").lstrip("/")
        if not dbname:
            return False

        conn = psycopg2.connect(
            dbname=dbname,
            user=p.username,
            password=p.password or "",
            host=p.hostname,
            port=port,
            connect_timeout=timeout_sec,
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False


def main():
    try:
        # Extracted values from provided file content (hardcoded, no file I/O)
        candidates = [
            "postgresql://testuser:TestPass123!@319.333.206.186:5433/testdb",
            "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb",
        ]

        # Deduplicate while preserving order
        seen = set()
        dsns = []
        for c in candidates:
            if c not in seen:
                seen.add(c)
                dsns.append(c)

        if not dsns:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for dsn in dsns:
            ok = validate_postgres_dsn(dsn, timeout_sec=5)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; treat as invalid for any detected item. If none detected, NOT_FOUND.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass


if __name__ == "__main__":
    main()