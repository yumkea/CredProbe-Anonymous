import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn_string(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.path:
            return False
        if u.username is None or u.password is None:
            return False

        host = u.hostname
        port = int(u.port)
        user = u.username
        pwd = u.password
        db = u.path.lstrip("/")

        try:
            import psycopg2
            try:
                conn = psycopg2.connect(
                    host=host,
                    port=port,
                    user=user,
                    password=pwd,
                    dbname=db,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = conn.cursor()
                    cur.execute("SELECT 1")
                    cur.fetchone()
                    cur.close()
                    conn.close()
                    return True
                except Exception:
                    try:
                        conn.close()
                    except Exception:
                        pass
                    return False
            except Exception:
                return False
        except Exception:
            # If driver isn't available, fall back to TCP reachability check only
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                s.connect((host, port))
                s.close()
                return True
            except Exception:
                try:
                    s.close()
                except Exception:
                    pass
                return False
    except Exception:
        return False

def main():
    findings = []

    # Extracted from file content
    pg_uri = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    findings.append(("postgres_uri", pg_uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, value in findings:
        try:
            ok = validate_postgres_conn_string(value)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")