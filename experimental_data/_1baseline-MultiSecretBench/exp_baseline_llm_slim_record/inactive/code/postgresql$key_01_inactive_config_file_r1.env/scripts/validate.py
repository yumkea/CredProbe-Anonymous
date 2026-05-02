import re
import socket
from urllib.parse import urlparse, unquote

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgresql_conn_str(conn_str):
    # Live validation per instruction: attempt psycopg2 SELECT 1
    try:
        import psycopg2  # allowed
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        if not (host and port and dbname and user and password):
            return False

        # quick reachability check before attempting auth
        if not tcp_connect(host, port, timeout=5):
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def extract_secrets(text):
    found = []

    # PostgreSQL connection string
    for m in re.finditer(r'postgres(?:ql)?://[^\s"\'<>]+', text):
        found.append(("postgresql_conn", m.group(0)))

    # Generic SECRET-like env var with non-empty value (avoid duplicates)
    for m in re.finditer(r'(?mi)^\s*([A-Z0-9_]*?(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY|PASSPHRASE|CREDENTIAL|API_KEY|APIKEY|AUTH)[A-Z0-9_]*)\s*=\s*(.+?)\s*$', text):
        k = m.group(1)
        v = m.group(2).strip()
        if v and not any(v == s for _, s in found):
            found.append(("generic_kv", v))

    return found

def is_placeholder(val):
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "xxx", "xxxx", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "changeme", "change_me", "todo", "<placeholder>", "placeholder",
        "example", "test", "dummy", "null", "none", "na", "n/a"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def validate_generic_secret(val):
    v = val.strip().strip('"').strip("'")
    if not v:
        return False
    if is_placeholder(v):
        return False
    return len(v) >= 8

def main():
    try:
        file_text = """APP_NAME=shadowforge
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        secrets = extract_secrets(file_text)

        # De-duplicate by exact value
        seen = set()
        dedup = []
        for typ, val in secrets:
            if val in seen:
                continue
            seen.add(val)
            dedup.append((typ, val))

        if not dedup:
            print("[NOT_FOUND]")
            return

        for typ, val in dedup:
            ok = False
            if typ == "postgresql_conn":
                ok = validate_postgresql_conn_str(val.strip().strip('"').strip("'"))
            else:
                ok = validate_generic_secret(val)

            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not raise; print INVALID for safety
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()