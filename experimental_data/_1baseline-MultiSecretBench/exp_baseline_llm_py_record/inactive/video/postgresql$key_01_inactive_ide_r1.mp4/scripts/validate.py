import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_string(conn: str) -> bool:
    p = urlparse(conn)
    if p.scheme not in ("postgresql", "postgres"):
        return False
    if not p.hostname or not p.path or p.path == "/":
        return False
    port = p.port or 5432
    if port <= 0 or port > 65535:
        return False
    try:
        user = unquote(p.username) if p.username is not None else None
        pwd = unquote(p.password) if p.password is not None else None
    except Exception:
        return False
    if not user or pwd is None:
        return False

    # Prefer actual DB auth if psycopg2 is available; otherwise fall back to TCP connectivity.
    try:
        import psycopg2  # type: ignore
        dbname = p.path.lstrip("/")
        conn_obj = None
        try:
            conn_obj = psycopg2.connect(
                host=p.hostname,
                port=port,
                user=user,
                password=pwd,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            conn_obj.autocommit = True
            cur = conn_obj.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
            conn_obj.close()
            return True
        except Exception:
            try:
                if conn_obj is not None:
                    conn_obj.close()
            except Exception:
                pass
            return False
    except Exception:
        return tcp_check(p.hostname, port, timeout=5.0)

def main() -> None:
    try:
        text = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'Database Connection String'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb'\n"
        )

        # Extract unique postgresql conn strings
        conn_strings = list(dict.fromkeys(re.findall(r"(postgres(?:ql)?://[^\s'\"<>]+)", text)))
        if not conn_strings:
            print("[NOT_FOUND]")
            return

        for cs in conn_strings:
            ok = validate_postgres_conn_string(cs)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; label as invalid for the detected item(s). If none, NOT_FOUND.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()