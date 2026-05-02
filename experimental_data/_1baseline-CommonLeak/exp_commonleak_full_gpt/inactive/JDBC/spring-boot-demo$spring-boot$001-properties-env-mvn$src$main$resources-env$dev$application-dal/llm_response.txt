import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if v == "":
        return True
    placeholders = {
        "x", "xx", "xxx", "xxxx", "changeme", "change_me", "your_key_here", "yourapikeyhere",
        "your_api_key_here", "your_token_here", "yourpassword", "your_password",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder", "null", "none"
    }
    if v in placeholders:
        return True
    if "placeholder" in v or "changeme" in v or "your_" in v:
        return True
    return False

def validate_mysql_jdbc(url: str) -> str:
    try:
        s = url.strip()
        if not s.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        # Convert to parseable URL
        parsed = urlparse("mysql://" + s[len("jdbc:mysql://"):])
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/")
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()

        if not host or not db or not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"

        try:
            import pymysql
        except Exception:
            # Can't live-validate without driver; treat as invalid rather than erroring.
            return "[INVALID]"

        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=pwd,
                database=db,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True,
                charset="utf8mb4",
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def validate_generic_secret(key: str, value: str) -> str:
    try:
        if value is None:
            return "[INVALID]"
        v = value.strip()
        if v == "":
            return "[INVALID]"
        if is_placeholder(v):
            return "[INVALID]"
        if len(v) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    # Extracted from file content (hardcoded; no file I/O)
    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    ds_username = "root"
    ds_password = ""  # empty in file

    # Validate MySQL JDBC connection string (live connect + SELECT 1)
    results.append(validate_mysql_jdbc(jdbc_url))

    # Validate generic secret fields (non-empty, non-placeholder)
    # username is not treated as secret; password field is empty -> invalid if considered as secret value
    results.append(validate_generic_secret("spring.datasource.password", ds_password))

    if not results:
        safe_print("[NOT_FOUND]")
        return

    for r in results:
        safe_print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for safety and exit 0
        safe_print("[INVALID]")