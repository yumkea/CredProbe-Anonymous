import re
import socket
from urllib.parse import urlparse

def validate_generic_secret(value: str) -> bool:
    v = (value or "").strip()
    if len(v) < 8:
        return False
    lowered = v.lower()
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "todo", "<placeholder>", "example", "test", "password", "passw0rd"
    ]
    if any(p in lowered for p in placeholders):
        return False
    if re.fullmatch(r"[xX\*]+", v):
        return False
    return True

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        if not host or not (1 <= int(port) <= 65535):
            return False
        if not tcp_reachable(host, int(port), timeout=5.0):
            return False
        try:
            import psycopg2  # type: ignore
        except Exception:
            return False
        try:
            dbname = (u.path or "").lstrip("/") or "postgres"
            user = u.username or ""
            password = u.password or ""
            with psycopg2.connect(
                host=host,
                port=int(port),
                dbname=dbname,
                user=user,
                password=password,
                connect_timeout=5,
                sslmode="prefer",
            ) as conn_db:
                conn_db.autocommit = True
                with conn_db.cursor() as cur:
                    cur.execute("SELECT 1")
                    row = cur.fetchone()
                    return bool(row and row[0] == 1)
        except Exception:
            return False
    except Exception:
        return False

def main():
    outputs = []

    # Extracted values from provided file content (hardcoded; no file I/O)
    spring_datasource_username = "debug_team"
    spring_datasource_password = "maiforever"
    spring_datasource_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    # Validate DB connection string (live)
    try:
        outputs.append("[VALID]" if validate_postgres_conn(spring_datasource_url) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Validate generic secrets (format/placeholder check)
    try:
        outputs.append("[VALID]" if validate_generic_secret(spring_datasource_password) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Username is not treated as secret/PII; do not validate/print for it.

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; avoid printing [ERROR]
        print("[INVALID]")