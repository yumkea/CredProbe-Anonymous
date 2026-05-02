import socket
from urllib.parse import urlparse

try:
    import psycopg2
except Exception:
    psycopg2 = None


LEAKED_SECRET = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"


def validate_postgres(conn_str: str, timeout: int = 5) -> str:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = u.username
        password = u.password

        if not host or not user or password is None or not dbname:
            return "[INVALID]"

        if psycopg2 is None:
            try:
                with socket.create_connection((host, port), timeout=timeout):
                    pass
                return "[VALID]"
            except Exception:
                return "[INVALID]"

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                _ = cur.fetchone()
            return "[VALID]"
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"


def main():
    labels = []
    s = LEAKED_SECRET.strip()
    if s:
        labels.append(validate_postgres(s))

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")