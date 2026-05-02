import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

try:
    import pymysql
except Exception:
    pymysql = None

CANDIDATES = [
    "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
]

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
    "your_token_here", "yourtoken", "todo", "tbd", "xxx", "xxxx", "example",
    "test", "<placeholder>", "placeholder", "null", "none"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    t = s.strip().lower()
    if t in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", t):
        return True
    if "your_" in t or "your-" in t:
        return True
    return False

def parse_mysql_jdbc_url(jdbc_url: str):
    if not jdbc_url.lower().startswith("jdbc:mysql://"):
        return None
    u = jdbc_url[len("jdbc:"):]
    p = urlparse(u)
    host = p.hostname
    port = p.port or 3306
    db = p.path.lstrip("/") if p.path else ""
    q = parse_qs(p.query or "")
    user = q.get("user", [None])[0]
    password = q.get("password", [None])[0]
    if user is not None:
        user = unquote(user)
    if password is not None:
        password = unquote(password)
    return host, port, db, user, password

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url: str) -> str:
    parsed = parse_mysql_jdbc_url(jdbc_url)
    if not parsed:
        return "[INVALID]"
    host, port, db, user, password = parsed
    if not host or not isinstance(port, int) or port <= 0 or port > 65535:
        return "[INVALID]"
    if not user or not password or is_placeholder(user) or is_placeholder(password):
        return "[INVALID]"
    if pymysql is None:
        return "[INVALID]"
    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db if db else None,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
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
        try:
            if tcp_reachable(host, port, timeout=5.0):
                return "[INVALID]"
        except Exception:
            pass
        return "[INVALID]"

def detect_candidates(texts):
    found = []
    for t in texts:
        if isinstance(t, str) and t.strip():
            found.append(t.strip())
    return found

def main():
    results = []
    found = detect_candidates(CANDIDATES)
    if not found:
        print("[NOT_FOUND]")
        return

    for item in found:
        if item.lower().startswith("jdbc:mysql://"):
            results.append(validate_mysql_jdbc(item))
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return
    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")