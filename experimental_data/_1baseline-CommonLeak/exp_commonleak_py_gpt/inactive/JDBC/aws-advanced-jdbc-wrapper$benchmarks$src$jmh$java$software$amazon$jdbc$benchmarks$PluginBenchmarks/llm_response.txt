import re
import socket
from urllib.parse import urlparse

def validate_postgres_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password:
            return False
        host = p.hostname
        port = p.port
        dbname = (p.path or "").lstrip("/")
        if not host or not port or not dbname:
            return False
        try:
            import psycopg2  # type: ignore
        except Exception:
            return False
        try:
            conn = psycopg2.connect(
                dbname=dbname,
                user=p.username,
                password=p.password,
                host=host,
                port=port,
                connect_timeout=int(max(1, timeout)),
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
            finally:
                conn.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    # Extracted from file content
    secrets = [
        ("postgres_uri", "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"),
    ]

    found_any = len(secrets) > 0
    if not found_any:
        print("[NOT_FOUND]")
        return

    for kind, value in secrets:
        try:
            if kind == "postgres_uri":
                ok = validate_postgres_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        print("[INVALID]")