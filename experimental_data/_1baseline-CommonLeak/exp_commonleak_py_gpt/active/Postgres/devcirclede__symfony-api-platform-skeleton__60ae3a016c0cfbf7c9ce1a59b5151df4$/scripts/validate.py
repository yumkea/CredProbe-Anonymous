import re, sys, socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    if not s:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "yourkeyhere", "your_key_here",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder", "xxx", "xxxx",
        "password", "secret", "apikey", "api_key"
    ]
    if s in placeholders:
        return True
    if any(p in s for p in ["your_", "changeme", "todo", "example", "<placeholder>", "placeholder"]):
        return True
    return False

def validate_generic_secret(value: str) -> bool:
    v = (value or "").strip()
    if is_placeholder(v):
        return False
    return len(v) >= 8

def validate_postgres_url(dburl: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
    except Exception:
        return False
    try:
        u = urlparse(dburl)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = u.username
        password = u.password
        if not host or not dbname or not user:
            return False
        conn = psycopg2.connect(
            host=host, port=port, dbname=dbname, user=user, password=password,
            connect_timeout=int(max(1, timeout))
        )
        try:
            conn.autocommit = True
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
            finally:
                try:
                    cur.close()
                except Exception:
                    pass
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    findings = []

    app_secret = "08300d857c9508b6cfdefb7789e4e836"
    database_url = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'

    if re.fullmatch(r"[0-9a-fA-F]{32}", app_secret or ""):
        findings.append(("generic_secret", app_secret))
    else:
        findings.append(("generic_secret_invalid", app_secret))

    if database_url:
        findings.append(("postgres_url", database_url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "postgres_url":
                ok = validate_postgres_url(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "generic_secret":
                ok = validate_generic_secret(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)