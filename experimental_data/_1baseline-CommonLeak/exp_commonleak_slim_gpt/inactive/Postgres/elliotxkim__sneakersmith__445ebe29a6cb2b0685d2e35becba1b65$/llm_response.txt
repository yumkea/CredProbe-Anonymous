import re
import base64
import json
import socket
from urllib.parse import urlparse, unquote

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxxx", "example", "test", "sample", "<placeholder>", "placeholder",
        "null", "none", "nil"
    }
    if s in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s):
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s or "password" in s):
        return True
    return False

def validate_generic_secret(v: str) -> bool:
    if v is None:
        return False
    s = v.strip()
    if len(s) < 8:
        return False
    if is_placeholder(s):
        return False
    return True

def validate_postgres_conn(conn: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        from psycopg2 import OperationalError
    except Exception:
        return False

    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/")
        user = unquote(u.username or "")
        password = unquote(u.password or "")

        if not host or not dbname or not user:
            return False

        # Quick TCP check to distinguish unreachable from auth failure; unreachable treated INVALID.
        try:
            with socket.create_connection((host, port), timeout=timeout):
                pass
        except Exception:
            return False

        try:
            conn_obj = psycopg2.connect(
                host=host, port=port, dbname=dbname, user=user, password=password,
                connect_timeout=int(max(1, timeout))
            )
            try:
                conn_obj.set_session(readonly=True, autocommit=True)
                cur = conn_obj.cursor()
                cur.execute("SELECT 1;")
                cur.fetchone()
                cur.close()
                conn_obj.close()
                return True
            except Exception:
                try:
                    conn_obj.close()
                except Exception:
                    pass
                return False
        except OperationalError:
            return False
        except Exception:
            return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    SQL_URL = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/ydumjrcw"
    CLOUD_NAME = "paulsg10"
    API_KEY = "721966153875552"
    API_SECRET = "oaH3O93G_GGRneNJcp2c975OTiI"

    # Detect and validate PostgreSQL connection string
    if isinstance(SQL_URL, str) and re.search(r"\bpostgres(?:ql)?://", SQL_URL):
        found_any = True
        try:
            ok = validate_postgres_conn(SQL_URL, timeout=5.0)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    # Generic secret detection/validation for API_KEY and API_SECRET (format/placeholder checks)
    for val in (API_KEY, API_SECRET):
        if isinstance(val, str) and val.strip():
            # Under-reporting: only consider as secret if variable name implies secret/key/token and length >= 8 or clearly nontrivial.
            found_any = True
            try:
                ok = validate_generic_secret(val)
                outputs.append("[VALID]" if ok else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not error; on any unexpected failure, output INVALID once.
        print("[INVALID]")