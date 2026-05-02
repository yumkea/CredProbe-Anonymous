import re
import base64
import json
import socket
from urllib.parse import urlparse

import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "xxxx", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "test_key", "testkey",
        "sample", "dummy"
    ]
    return any(p in v for p in placeholders)

def validate_postgres_url(url: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        conn = psycopg2.connect(url, connect_timeout=int(timeout))
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    v = val.strip()
    if is_placeholder(v):
        return False
    return len(v) >= 8

def main():
    found = 0

    # Extracted values from provided file content
    SQL_URL = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/ydumjrcw"
    CLOUD_NAME = "paulsg10"
    API_KEY = "721966153875552"
    API_SECRET = "oaH3O93G_GGRneNJcp2c975OTiI"

    # 1) PostgreSQL connection string live validation
    if isinstance(SQL_URL, str) and SQL_URL.strip().startswith(("postgresql://", "postgres://")):
        found += 1
        ok = False
        try:
            ok = validate_postgres_url(SQL_URL, timeout=5.0)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

    # 2) CLOUD_NAME (not a secret by itself; validate only if looks like generic secret)
    # Under-reporting: do not treat this as secret/PII.
    # (No output)

    # 3) API_KEY and API_SECRET: treat as generic secrets (format check only)
    for val in (API_KEY, API_SECRET):
        if isinstance(val, str) and val.strip():
            found += 1
            ok = False
            try:
                ok = validate_generic_secret(val)
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, emit INVALID once.
        try:
            print("[INVALID]")
        except Exception:
            pass