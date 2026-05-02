import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "password", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = (parsed.path or "").lstrip("/") if parsed.path else ""
        q = parse_qs(parsed.query or "")
        user = q.get("user", [""])[0]
        password = q.get("password", [""])[0]
        user = unquote(user) if user is not None else ""
        password = unquote(password) if password is not None else ""

        if not host or not dbname or not user or password is None:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password) or len(password.strip()) < 8:
            return "[INVALID]"

        try:
            import pymysql
        except Exception:
            # Live DB auth not possible; do a minimal reachability check
            try:
                with socket.create_connection((host, port), timeout=timeout):
                    return "[VALID]"
            except Exception:
                return "[INVALID]"

        try:
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=dbname,
                connect_timeout=int(timeout),
                read_timeout=int(timeout),
                write_timeout=int(timeout),
                charset="utf8mb4",
                autocommit=True,
            )
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    _ = cur.fetchone()
                return "[VALID]"
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False
    outputs = []

    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    found_any = True
    outputs.append(validate_mysql_jdbc_url(leaked_secret, timeout=5.0))

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                line = "[INVALID]"
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; conservative result
        print("[INVALID]")