import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

def safe_print(label):
    sys.stdout.write(label + "\n")

PLACEHOLDER_RE = re.compile(r"^(?:x{3,}|your[_\- ]?(?:password|pass|pwd|secret|token|key|api[_\- ]?key)|changeme|change_me|todo|tbd|example|test|pass|pwd|admin|root|public|enter|none|<.*?>)$", re.IGNORECASE)

def is_placeholder(s: str) -> bool:
    s2 = s.strip()
    if not s2:
        return True
    if PLACEHOLDER_RE.match(s2):
        return True
    if s2.lower() in {"password", "secret", "token", "key"}:
        return True
    return False

def validate_generic_secret(value: str) -> bool:
    v = value.strip()
    if is_placeholder(v):
        return False
    return len(v) >= 8

def validate_email(value: str) -> bool:
    v = value.strip()
    if len(v) > 254:
        return False
    if not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+", v):
        return False
    return True

def parse_db_url(db_url: str):
    # Accept postgres:// and postgresql://
    try:
        u = urlparse(db_url)
        if u.scheme not in {"postgres", "postgresql"}:
            return None
        host = u.hostname
        port = u.port or 5432
        user = u.username
        password = u.password
        dbname = (u.path or "").lstrip("/") if u.path else ""
        if not host or not user or password is None:
            return None
        return {"host": host, "port": port, "user": user, "password": password, "dbname": dbname}
    except Exception:
        return None

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_live(db_url: str) -> bool:
    # Try psycopg2 connect; if not possible (no route), treat as INVALID as "not usable now"
    info = parse_db_url(db_url)
    if not info:
        return False
    # First check TCP reachability to avoid long hangs in driver
    if not tcp_reachable(info["host"], info["port"], timeout=5.0):
        return False
    try:
        import psycopg2
        conn = psycopg2.connect(
            host=info["host"],
            port=info["port"],
            user=info["user"],
            password=info["password"],
            dbname=info["dbname"] or "postgres",
            connect_timeout=5,
            sslmode="prefer",
        )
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

def main():
    try:
        # Extracted candidates from provided file content (embedded literals; no I/O)
        # 1) PostgreSQL connection string example contains real-looking host/user/password
        pg_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/homeassistant?client_encoding=utf8"
        # 2) Email in Nginx Proxy Manager initial login
        email = "admin@example.com"

        findings = [
            ("postgresql_url", pg_url),
            ("email", email),
        ]

        outputs = []
        for kind, value in findings:
            try:
                if kind == "postgresql_url":
                    ok = validate_postgres_live(value)
                elif kind == "email":
                    ok = validate_email(value)
                else:
                    ok = validate_generic_secret(value)
                outputs.append("[VALID]" if ok else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

        if not outputs:
            safe_print("[NOT_FOUND]")
        else:
            for line in outputs:
                safe_print(line)
    except Exception:
        # Must not crash; per instructions, print INVALID on error
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()