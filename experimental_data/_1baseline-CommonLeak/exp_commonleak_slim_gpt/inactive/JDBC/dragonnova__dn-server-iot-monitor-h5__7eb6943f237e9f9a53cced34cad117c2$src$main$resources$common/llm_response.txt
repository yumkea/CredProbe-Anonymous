import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "testing", "demo",
        "password", "pass", "secret", "token", "key"
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not port:
            return False
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url: str, username: str, password: str) -> str:
    try:
        import pymysql  # allowed
        u = jdbc_url.strip()
        if u.startswith("jdbc:mysql://"):
            u = u[len("jdbc:"):]
        # handle possible XML &amp;
        u = u.replace("&amp;", "&")
        p = urlparse(u)
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/") or None

        q_user = None
        q_pass = None
        if p.query:
            q = {}
            for part in p.query.split("&"):
                if "=" in part:
                    k, v = part.split("=", 1)
                    q[k] = v
            if "user" in q:
                q_user = unquote(q["user"])
            if "password" in q:
                q_pass = unquote(q["password"])

        user = (username or q_user or "").strip()
        pwd = (password or q_pass or "").strip()

        if not host or not user or not pwd:
            return "[INVALID]"

        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=pwd,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            ssl_disabled=True,
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return "[VALID]"
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def validate_generic_secret(val: str) -> str:
    try:
        v = (val or "").strip()
        if is_placeholder(v):
            return "[INVALID]"
        if len(v) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    # Extracted from file content (hardcoded as literals)
    jdbc_url_1 = "jdbc:mysql://121.40.48.98:3306/chiot?autoReconnect=true&useUnicode=true&characterEncoding=utf-8&zeroDateTimeBehavior=convertToNull"
    jdbc_user_1 = "iotadmin"
    jdbc_pass_1 = "uIkjy1huic"

    jdbc_url_2 = "jdbc:mysql://10.79.26.211:3306/chiot?autoReconnect=true&amp;useUnicode=true&amp;zeroDateTimeBehavior=convertToNull&characterEncoding=utf-8&noDatetimeStringSync=true"
    jdbc_user_2 = "test"
    jdbc_pass_2 = "test"

    # Validate DB connection strings (live)
    findings.append(lambda: validate_mysql_jdbc(jdbc_url_1, jdbc_user_1, jdbc_pass_1))
    findings.append(lambda: validate_mysql_jdbc(jdbc_url_2, jdbc_user_2, jdbc_pass_2))

    # Also validate generic secrets for passwords found (as per requirements)
    findings.append(lambda: validate_generic_secret(jdbc_pass_1))
    findings.append(lambda: validate_generic_secret(jdbc_pass_2))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    any_printed = False
    for f in findings:
        try:
            safe_print(f())
        except Exception:
            safe_print("[INVALID]")
        any_printed = True

    if not any_printed:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; must not print [ERROR]
        safe_print("[INVALID]")
        sys.exit(0)