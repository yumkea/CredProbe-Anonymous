import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "password",
        "pass", "secret", "token", "apikey", "api_key"
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, username: str = None, password: str = None) -> str:
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/")
        qs = parse_qs(parsed.query or "")

        user_q = (qs.get("user", [None])[0] or qs.get("username", [None])[0])
        pass_q = (qs.get("password", [None])[0] or qs.get("pass", [None])[0])

        user = username if (username is not None and username != "") else user_q
        pw = password if (password is not None and password != "") else pass_q

        if not host or not db or not user or pw is None:
            return "[INVALID]"

        if is_placeholder(user) or is_placeholder(pw):
            return "[INVALID]"

        try:
            import pymysql
        except Exception:
            return "[INVALID]"

        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=pw,
                database=db,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True,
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

def main():
    findings = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    username = "root"
    password = ""  # empty in file

    findings.append(("mysql_jdbc", (jdbc_url, username, password)))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, data in findings:
        if kind == "mysql_jdbc":
            jdbc_url_v, user_v, pw_v = data
            safe_print(validate_mysql_jdbc_url(jdbc_url_v, user_v, pw_v))
        else:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            safe_print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)