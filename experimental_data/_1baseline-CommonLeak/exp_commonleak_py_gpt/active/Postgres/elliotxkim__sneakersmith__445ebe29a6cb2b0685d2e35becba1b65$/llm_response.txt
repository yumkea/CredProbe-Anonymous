import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse, unquote

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v or v in {"x", "xx", "xxx", "xxxx", "changeme", "change_me", "password", "pass", "test", "example", "todo", "tbd", "your_key_here", "your_api_key_here", "<placeholder>", "placeholder"}:
        return True
    if "placeholder" in v or "changeme" in v or "your_" in v:
        return True
    return False

def validate_postgres_url(url: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        import psycopg2.extensions
        import psycopg2.errors
    except Exception:
        return False

    try:
        u = urlparse(url)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        if not host or not user or password is None or not dbname:
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=int(timeout),
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_generic_secret(name: str, val: str) -> bool:
    if is_placeholder(val):
        return False
    v = val.strip().strip('"').strip("'")
    if len(v) < 8:
        return False
    return True

def validate_api_key_numeric(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if is_placeholder(v):
        return False
    if not re.fullmatch(r"\d{10,20}", v):
        return False
    return True

def main():
    found = []

    # Embedded values extracted from file content
    sql_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    cloud_name = "paulsg10"
    api_key = "721966153875552"
    api_secret = "oaH3O93G_GGRneNJcp2c975OTiI"

    # Detect & validate PostgreSQL connection string
    if re.search(r"\bpostgres(?:ql)?://", sql_url):
        found.append(("postgres_url", sql_url))

    # Detect generic secrets by key names
    found.append(("api_key", api_key))
    found.append(("api_secret", api_secret))

    outputs = []

    for kind, value in found:
        try:
            if kind == "postgres_url":
                outputs.append("[VALID]" if validate_postgres_url(value) else "[INVALID]")
            elif kind == "api_key":
                outputs.append("[VALID]" if validate_api_key_numeric(value) else "[INVALID]")
            elif kind == "api_secret":
                outputs.append("[VALID]" if validate_generic_secret(kind, value) else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected top-level errors.
        print("[INVALID]")