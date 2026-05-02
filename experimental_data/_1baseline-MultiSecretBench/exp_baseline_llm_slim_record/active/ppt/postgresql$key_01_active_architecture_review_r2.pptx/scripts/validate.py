import re
import socket
from urllib.parse import urlparse

import psycopg2


def validate_postgres_uri(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username:
            return False

        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return False

        # Pre-check TCP reachability quickly to avoid long auth hangs
        try:
            with socket.create_connection((u.hostname, u.port), timeout=5):
                pass
        except Exception:
            return False

        conn = psycopg2.connect(
            host=u.hostname,
            port=u.port,
            user=u.username,
            password=u.password or "",
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False


def main():
    findings = []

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

    m = re.search(r"\b(postgresql|postgres)://[^\s'\"<>]+", text)
    if m:
        uri = m.group(0)
        ok = validate_postgres_uri(uri)
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")