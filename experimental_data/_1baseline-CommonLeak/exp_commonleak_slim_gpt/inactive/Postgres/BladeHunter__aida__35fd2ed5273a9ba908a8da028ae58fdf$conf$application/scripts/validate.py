import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "test", "dummy", "<placeholder>", "replace_me", "replace-me",
        "password", "pass", "secret", "token", "key", "xxxxxxxx", "xxxxxx", "xxx", "none", "null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    s = val.strip()
    if len(s) < 8:
        return False
    if is_placeholder(s):
        return False
    return True

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    u = urlparse(uri)
    host = u.hostname
    port = u.port or 5432
    user = u.username
    pwd = u.password
    dbname = (u.path or "").lstrip("/") or None
    if not host or not user or pwd is None:
        return False
    try:
        import psycopg2
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
            dbname=dbname,
            connect_timeout=int(max(1, timeout))
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            _ = cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    outputs = []

    # Extracted from file content
    app_secret = "dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL"
    pg_uri = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    mongo_seed = "127.0.0.1:27017"

    # Validate application.secret as generic secret
    try:
        outputs.append("[VALID]" if validate_generic_secret(app_secret) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Validate PostgreSQL connection string by live connection + SELECT 1
    try:
        outputs.append("[VALID]" if validate_postgres_conn(pg_uri, timeout=5.0) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Validate Mongo seed host:port via TCP connectivity check (best-effort live validation)
    try:
        m = re.fullmatch(r"\s*([A-Za-z0-9\.\-]+):(\d{1,5})\s*", mongo_seed)
        if not m:
            outputs.append("[INVALID]")
        else:
            host = m.group(1)
            port = int(m.group(2))
            if 1 <= port <= 65535 and tcp_reachable(host, port, timeout=3.0):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for the single failed run if something unexpected occurs
        print("[INVALID]")