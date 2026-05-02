import re
import sys
import socket
from urllib.parse import urlparse

import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "sample", "test", "dummy", "placeholder", "<placeholder>",
        "xxx", "xxxx", "password", "pass", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_postgres_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        from psycopg2 import OperationalError
    except Exception:
        return False

    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.username:
            return False

        host = parsed.hostname
        port = parsed.port or 5432
        dbname = (parsed.path or "").lstrip("/") or "postgres"
        user = parsed.username
        password = parsed.password or ""
        if is_placeholder(password) or is_placeholder(user):
            return False

        conn = None
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                dbname=dbname,
                user=user,
                password=password,
                connect_timeout=int(max(1, min(10, timeout)))
            )
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            try:
                cur.close()
            except Exception:
                pass
            return row is not None and row[0] == 1
        except Exception:
            return False
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    # Embedded extracted secret from provided file content
    secrets = [
        ("postgres_uri", "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"),
    ]

    found_any = False
    outputs = []

    for kind, value in secrets:
        if not value or is_placeholder(value):
            found_any = True
            outputs.append("[INVALID]")
            continue

        found_any = True
        if kind == "postgres_uri":
            ok = validate_postgres_uri(value, timeout=5.0)
            outputs.append("[VALID]" if ok else "[INVALID]")
        else:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)