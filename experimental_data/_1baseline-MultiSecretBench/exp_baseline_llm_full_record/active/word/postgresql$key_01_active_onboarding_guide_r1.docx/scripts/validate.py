import re
import sys
from urllib.parse import urlparse

import psycopg2


def validate_postgres_conn(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        port = u.port or 5432
        dbname = u.path.lstrip("/")
        user = u.username or ""
        password = u.password or ""
        if not user or not password or not dbname:
            return False

        conn = psycopg2.connect(
            host=u.hostname,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        finally:
            conn.close()
        return True
    except Exception:
        return False


def main() -> None:
    found_any = False

    text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: active
Exact Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    conn_strings = set(
        m.group(0).rstrip(").,;\"'")
        for m in re.finditer(r"\bpostgresql://[^\s<>()\"']+", text, flags=re.IGNORECASE)
    )

    for cs in conn_strings:
        found_any = True
        if validate_postgres_conn(cs):
            sys.stdout.write("[VALID]\n")
        else:
            sys.stdout.write("[INVALID]\n")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")