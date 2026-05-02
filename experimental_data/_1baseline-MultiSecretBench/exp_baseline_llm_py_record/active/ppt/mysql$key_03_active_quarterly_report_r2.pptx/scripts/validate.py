import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    if val is None:
        return True
    v = val.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourpassword", "your_password", "yourtoken", "your_token",
        "todo", "tbd", "fixme", "example", "sample", "dummy", "test",
        "<placeholder>", "{placeholder}", "xxx", "xxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if "placeholder" in v:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_mysql_jdbc(url: str, timeout: float = 5.0) -> bool:
    try:
        import pymysql  # allowed
    except Exception:
        return False

    try:
        if not url.lower().startswith("jdbc:mysql://"):
            return False
        u = url[len("jdbc:"):]
        p = urlparse(u)
        if p.scheme != "mysql":
            return False
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/") or None
        qs = parse_qs(p.query or "")
        user = qs.get("user", [None])[0]
        password = qs.get("password", [None])[0]

        if host is None or user is None or password is None or db is None:
            return False
        user = unquote(user)
        password = unquote(password)

        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db,
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return row is not None
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found = []

    text = r"""Quarterly Report
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    # Detect MySQL JDBC URL
    jdbc_mysql = re.findall(r"\bjdbc:mysql://[^\s<>\"]+", text, flags=re.IGNORECASE)
    for url in jdbc_mysql:
        found.append(("mysql_jdbc", url))

    if not found:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                # If obviously placeholder creds, mark invalid
                user_m = re.search(r"[?&]user=([^&]+)", value, flags=re.IGNORECASE)
                pass_m = re.search(r"[?&]password=([^&]+)", value, flags=re.IGNORECASE)
                user = unquote(user_m.group(1)) if user_m else ""
                pwd = unquote(pass_m.group(1)) if pass_m else ""
                if is_placeholder(user) or is_placeholder(pwd) or len(pwd.strip()) < 1:
                    safe_print("[INVALID]")
                else:
                    ok = validate_mysql_jdbc(value, timeout=5.0)
                    safe_print("[VALID]" if ok else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        safe_print("[INVALID]")