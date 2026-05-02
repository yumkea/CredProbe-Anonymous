import re
import sys
import socket
from urllib.parse import urlparse

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your-api-key", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "example",
        "test", "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v or ""):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_generic_secret(value: str) -> bool:
    if not value or not isinstance(value, str):
        return False
    if is_placeholder(value):
        return False
    if len(value.strip()) < 8:
        return False
    # Allow common base64-ish / random strings
    if re.fullmatch(r"[A-Za-z0-9+/=_\-]{8,}", value.strip()):
        return True
    # Otherwise accept non-empty long enough as "format ok"
    return True

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(conn_url: str) -> bool:
    try:
        import psycopg2  # allowed
        u = urlparse(conn_url)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = u.username
        password = u.password
        if not host or not user or password is None or not dbname:
            return False
        conn = psycopg2.connect(
            host=host, port=port, dbname=dbname, user=user, password=password,
            connect_timeout=5
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_mongo_seed(seed: str) -> bool:
    # Not a secret by itself; do connectivity check as requested for DB categories.
    # However requirement: output per secret/PII found. This is a DB config endpoint, treat as a finding.
    try:
        import pymongo  # allowed
        # seed like "127.0.0.1:27017"
        if not seed or not isinstance(seed, str):
            return False
        if not re.fullmatch(r"[A-Za-z0-9\.\-]+:\d{2,5}", seed.strip()):
            return False
        client = pymongo.MongoClient("mongodb://" + seed.strip(), serverSelectionTimeoutMS=5000, connectTimeoutMS=5000)
        try:
            client.admin.command("ping")
            return True
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    findings = []

    # Embedded extracted values from provided file content
    application_secret = "dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL"
    pg_conn = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    morphia_seed = "127.0.0.1:27017"

    # Detect/validate: Generic secret (application.secret)
    findings.append(("generic_secret", application_secret, validate_generic_secret(application_secret)))

    # Detect/validate: PostgreSQL connection string
    findings.append(("postgresql_conn", pg_conn, validate_postgres_conn(pg_conn)))

    # Detect/validate: Mongo seed endpoint (connectivity/ping)
    findings.append(("mongodb_seed", morphia_seed, validate_mongo_seed(morphia_seed)))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for _, _, ok in findings:
        safe_print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; do not print [ERROR]
        try:
            safe_print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)