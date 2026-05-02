import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "example", "test", "dummy",
        "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if "your" in v and ("key" in v or "secret" in v or "token" in v or "password" in v):
        return True
    if v.strip("*") in ("x", "xx", "xxx", "xxxx", "xxxxx"):
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    if is_placeholder(val):
        return False
    if len(val.strip()) < 8:
        return False
    # If it looks base64-ish, ensure decodable (lenient)
    v = val.strip()
    if re.fullmatch(r"[A-Za-z0-9+/=_-]{16,}", v):
        b64 = v.replace("-", "+").replace("_", "/")
        pad = (-len(b64)) % 4
        b64p = b64 + ("=" * pad)
        try:
            base64.b64decode(b64p, validate=False)
        except Exception:
            # still allow as generic secret if otherwise strong
            pass
    return True

def validate_postgres_conn(url: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2  # type: ignore
    except Exception:
        return False
    try:
        u = urlparse(url)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or u.port is None:
            return False
        dbname = (u.path or "").lstrip("/") or "postgres"
        user = u.username or ""
        password = u.password or ""
        conn = psycopg2.connect(
            host=u.hostname,
            port=u.port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=int(max(1, timeout)),
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            row = cur.fetchone()
            cur.close()
            return row is not None and row[0] == 1
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_mongo_seed(seed: str, timeout: float = 3.0) -> bool:
    # Per requirements: Cassandra contact_points use TCP, MongoDB should use pymongo ping if connection string.
    # Here we only have seeds like host:port; do a TCP connectivity check to avoid false "VALID".
    try:
        host, port_s = seed.rsplit(":", 1)
        port = int(port_s)
        with socket.create_connection((host.strip(), port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    results = []

    # Extracted from file content:
    application_secret = "dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL"
    postgres_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    morphia_seed = "127.0.0.1:27017"

    # 1) Generic secret: application.secret
    try:
        results.append("[VALID]" if validate_generic_secret(application_secret) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # 2) Database: PostgreSQL connection string (live connect + SELECT 1)
    try:
        results.append("[VALID]" if validate_postgres_conn(postgres_url, timeout=5.0) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # 3) Mongo seed host:port (TCP reachability only)
    try:
        results.append("[VALID]" if validate_mongo_seed(morphia_seed, timeout=3.0) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            sys.stdout.write(r + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)