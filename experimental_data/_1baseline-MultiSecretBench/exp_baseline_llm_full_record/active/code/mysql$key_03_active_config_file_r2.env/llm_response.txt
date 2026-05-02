import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse, parse_qs

import pymysql


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "dummy", "none", "null"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = (parsed.path or "").lstrip("/") if parsed.path else ""
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [None])[0]
        password = (qs.get("password") or [None])[0]
        if not host or not dbname or not user or password is None:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"
        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=dbname,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                charset="utf8mb4",
                cursorclass=pymysql.cursors.Cursor,
                autocommit=True,
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                if row and row[0] == 1:
                    return "[VALID]"
                return "[INVALID]"
        except Exception:
            # If auth fails or any error occurs, mark invalid.
            # (We avoid differentiating unreachable vs invalid to prevent crashes.)
            return "[INVALID]"
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"


def extract_findings(text: str):
    findings = []
    # MySQL JDBC URL
    m = re.search(r'LEAKED_SECRET\s*=\s*(".*?"|\'.*?\'|[^\r\n#]+)', text)
    if m:
        raw = m.group(1).strip()
        if (raw.startswith('"') and raw.endswith('"')) or (raw.startswith("'") and raw.endswith("'")):
            raw = raw[1:-1]
        raw = raw.strip()
        if raw:
            findings.append(("mysql_jdbc", raw))
    return findings


def main():
    file_text = (
        'APP_NAME=shadowforge\n'
        'SECRET_TYPE="MySQL JDBC URL"\n'
        'SECRET_STATUS="active"\n'
        'LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"\n'
        'FEATURE_CAPTURE=true\n'
        'REQUEST_TIMEOUT=30\n'
    )

    findings = extract_findings(file_text)
    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "mysql_jdbc":
                sys.stdout.write(validate_mysql_jdbc_url(value) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID per found item isn't possible here, so safest single INVALID.
        sys.stdout.write("[INVALID]\n")