import re
import sys
import json
import base64
from urllib.parse import urlparse, parse_qs
import socket

import requests

TIMEOUT = 5


def safe_print(label):
    sys.stdout.write(label + "\n")


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "password", "pass", "token", "key"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v or "replace" in v:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def validate_email(email: str) -> bool:
    if not email or len(email) > 254:
        return False
    return re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", email) is not None


def validate_openai_key_live(key: str) -> bool:
    if not key or not key.startswith("sk-") or len(key) < 20:
        return False
    if is_placeholder(key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def tcp_reachable(host: str, port: int) -> bool:
    if not host or not (1 <= int(port) <= 65535):
        return False
    try:
        with socket.create_connection((host, int(port)), timeout=TIMEOUT):
            return True
    except Exception:
        return False


def validate_mysql_conn_live(conn: str) -> bool:
    try:
        import pymysql
    except Exception:
        return False

    try:
        u = urlparse(conn)
        if u.scheme not in ("mysql", "mysql+pymysql"):
            return False
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/") or None

        user = None
        password = None
        if u.username is not None:
            user = u.username
        if u.password is not None:
            password = u.password

        q = parse_qs(u.query or "")
        if "user" in q and q["user"]:
            user = q["user"][0]
        if "password" in q and q["password"]:
            password = q["password"][0]

        if not host or not user or password is None:
            return False

        if is_placeholder(user) or is_placeholder(password):
            return False

        # Live validation: connect and SELECT 1 (read-only)
        try:
            conn_obj = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=db,
                connect_timeout=TIMEOUT,
                read_timeout=TIMEOUT,
                write_timeout=TIMEOUT,
                autocommit=True,
            )
            try:
                with conn_obj.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                return True
            finally:
                try:
                    conn_obj.close()
                except Exception:
                    pass
        except Exception:
            return False
    except Exception:
        return False


def main():
    outputs = []

    # Embedded extracted values (do not print them)
    openai_key = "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"
    mysql_conn = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    email = "ishaan@berri.ai"

    # Validate OpenAI token live
    try:
        outputs.append("[VALID]" if validate_openai_key_live(openai_key) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Validate MySQL connection string live
    try:
        conn = mysql_conn.strip()
        if conn.lower().startswith("jdbc:"):
            conn = conn[5:]
        outputs.append("[VALID]" if validate_mysql_conn_live(conn) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Validate email format
    try:
        outputs.append("[VALID]" if validate_email(email) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        safe_print("[NOT_FOUND]")
        return

    for o in outputs:
        safe_print(o)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        try:
            safe_print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)