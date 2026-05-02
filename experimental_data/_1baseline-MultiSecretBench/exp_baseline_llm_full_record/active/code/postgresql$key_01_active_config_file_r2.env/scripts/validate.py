import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username) if u.username else None
        pwd = unquote(u.password) if u.password else None
        dbname = (u.path or "").lstrip("/") or None
        if not host or not user or pwd is None or not dbname:
            return False

        try:
            import psycopg2
            conn = psycopg2.connect(
                dbname=dbname,
                user=user,
                password=pwd,
                host=host,
                port=port,
                connect_timeout=int(timeout),
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                row = cur.fetchone()
                cur.close()
                conn.close()
                return row == (1,)
            except Exception:
                try:
                    conn.close()
                except Exception:
                    pass
                return False
        except Exception:
            # If psycopg2 isn't available or connect fails, treat as invalid per requirements
            return False
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"(postgres(?:ql)?://[^"\s]+)"', content)
        if m:
            found.append(("postgres_uri", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            try:
                if typ == "postgres_uri":
                    ok = validate_postgres_uri(val, timeout=5.0)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; output something and exit 0
        print("[INVALID]")

if __name__ == "__main__":
    main()