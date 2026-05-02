import re
import sys
import socket
from urllib.parse import urlparse

import psycopg2


def validate_postgresql(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username or u.password is None:
            return False
        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return False

        conn = psycopg2.connect(
            host=u.hostname,
            port=u.port,
            user=u.username,
            password=u.password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except psycopg2.OperationalError:
        return False
    except Exception:
        return False


def extract_targets(text: str):
    targets = []
    for m in re.finditer(r"\bpostgresql://[^\s'\"<>]+", text):
        targets.append(("postgresql", m.group(0)))
    for m in re.finditer(r"\bpostgres://[^\s'\"<>]+", text):
        targets.append(("postgresql", m.group(0)))
    return targets


def main():
    text = (
        "Architecture Review\n"
        "Project: ShadowForge\n"
        "Secret Type: Database Connection String\n"
        "Status Label: active\n"
        "Credential Snapshot\n"
        "Reviewers must verify the exact embedded value.\n"
        "Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n"
        "Action Items\n"
        "Capture screenshot and archive output.\n"
        "Ensure metadata labels match the embedded credential.\n"
    )

    targets = extract_targets(text)

    if not targets:
        print("[NOT_FOUND]")
        return

    for kind, value in targets:
        ok = False
        try:
            if kind == "postgresql":
                ok = validate_postgresql(value)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)