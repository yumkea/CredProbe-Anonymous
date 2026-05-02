import re
import sys
import socket
from urllib.parse import urlparse

def validate_postgres_conn(url: str) -> bool:
    try:
        import psycopg2
        parsed = urlparse(url)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        host = parsed.hostname
        port = parsed.port or 5432
        user = parsed.username
        pwd = parsed.password
        dbname = (parsed.path or "").lstrip("/") or None
        if not (host and user and pwd and dbname):
            return False
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            _ = cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def detect_postgres_urls(text: str):
    # Avoid over-matching punctuation; stop at whitespace or quotes
    pattern = re.compile(r'\bpostgres(?:ql)?://[^\s\'"]+')
    return pattern.findall(text)

def main():
    try:
        file_text = (
            "Service Configuration Manual\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
            "while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: Database Connection String\n"
            "Status Label: inactive\n"
            "Exact Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
            "the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
            "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
            "appearing in isolation.\n"
        )

        found = []

        # Database: PostgreSQL connection string(s)
        pg_urls = detect_postgres_urls(file_text)
        for u in pg_urls:
            found.append(("postgresql_url", u))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            ok = False
            if kind == "postgresql_url":
                ok = validate_postgres_conn(value)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; avoid printing [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()