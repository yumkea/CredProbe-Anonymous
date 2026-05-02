import re
import sys
from urllib.parse import urlparse

import psycopg2


LEAKED = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"


def validate_postgres_uri(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None:
            return False
        port = u.port or 5432
        dbname = u.path.lstrip("/")
        if not dbname:
            return False

        conn = psycopg2.connect(
            dbname=dbname,
            user=u.username,
            password=u.password,
            host=u.hostname,
            port=port,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False


def main() -> None:
    try:
        findings = []
        if re.search(r"\bpostgres(?:ql)?://[^\s'\"<>]+", LEAKED):
            findings.append(("postgres_uri", LEAKED))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, v in findings:
            ok = validate_postgres_uri(v)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")


if __name__ == "__main__":
    main()