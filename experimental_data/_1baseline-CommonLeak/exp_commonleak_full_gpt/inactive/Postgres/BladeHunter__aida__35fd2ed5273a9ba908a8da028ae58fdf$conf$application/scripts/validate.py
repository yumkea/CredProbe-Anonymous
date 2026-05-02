import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

def print_label(ok: bool):
    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "yourtoken", "your_token", "todo", "tbd", "example", "test", "xxx",
        "<placeholder>", "placeholder", "secret", "password", "pass", "key", "token"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if re.search(r"(your|change|todo|tbd|example).{0,10}(key|token|secret|password)", v):
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    if is_placeholder(val):
        return False
    if len(val.strip()) < 8:
        return False
    if not re.fullmatch(r"[A-Za-z0-9+/=_\-\.]{16,}", val.strip()):
        return False
    return True

def validate_pg_conn(conn: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        import psycopg2.extensions
        u = urlparse(conn)
        if u.scheme not in ("postgres", "postgresql"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = u.username
        password = u.password
        dbname = (u.path or "").lstrip("/") or None
        if not host or not user or password is None or not dbname:
            return False
        dsn = {
            "host": host,
            "port": port,
            "user": user,
            "password": password,
            "dbname": dbname,
            "connect_timeout": int(max(1, min(10, timeout))),
            "sslmode": "prefer",
        }
        conn_obj = psycopg2.connect(**dsn)
        try:
            conn_obj.set_session(readonly=True, autocommit=True)
            with conn_obj.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn_obj.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_mongo_seed(seed: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
        host, port = seed.split(":")
        port = int(port)
        client = pymongo.MongoClient(
            host=host,
            port=port,
            serverSelectionTimeoutMS=int(timeout * 1000),
            connectTimeoutMS=int(timeout * 1000),
            socketTimeoutMS=int(timeout * 1000),
        )
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from file content:
    application_secret = "dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL"
    pg_conn = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    mongo_seed = "127.0.0.1:27017"

    # 1) Generic secret: application.secret
    found_any = True
    try:
        print_label(validate_generic_secret(application_secret))
    except Exception:
        print_label(False)

    # 2) PostgreSQL connection string (live connect + SELECT 1)
    found_any = True
    try:
        print_label(validate_pg_conn(pg_conn, timeout=5.0))
    except Exception:
        print_label(False)

    # 3) Mongo seed host:port (live ping)
    found_any = True
    try:
        print_label(validate_mongo_seed(mongo_seed, timeout=5.0))
    except Exception:
        print_label(False)

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID and exit 0
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)