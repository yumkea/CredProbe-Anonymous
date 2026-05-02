import re
import sys
import socket
from urllib.parse import urlparse

import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your token", "your_token", "todo", "tbd", "example", "sample", "xxx",
        "<placeholder>", "placeholder", "replace_me", "password", "passw0rd"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "replace", "dummy"]):
        return True
    return False

def validate_postgres_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        user = p.username
        password = p.password
        dbname = (p.path or "").lstrip("/") or None
        if not (host and user and password and dbname):
            return False

        try:
            import psycopg2
        except Exception:
            return False

        conn = None
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
            return True
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    outputs = []

    text = """Quarterly Report
Project: ShadowForge
Secret Type: Database Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    # Extract PostgreSQL connection string
    pg_matches = re.findall(r'\bpostgresql://[^\s"\'<>]+', text)
    pg_matches += re.findall(r'\bpostgres://[^\s"\'<>]+', text)
    pg_matches = list(dict.fromkeys(pg_matches))

    for uri in pg_matches:
        try:
            if is_placeholder(uri):
                outputs.append("[INVALID]")
                continue
            ok = validate_postgres_conn(uri)
            outputs.append("[VALID]" if ok else "[INVALID]")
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
        # Must not crash; print INVALID on unexpected error
        print("[INVALID]")