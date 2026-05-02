import re
import sys
from urllib.parse import urlparse, parse_qs

PLACEHOLDERS = {
    "changeme", "change_me", "yourpassword", "your_password", "yourpass", "your_pass",
    "yourkey", "your_key", "yourapikey", "your_api_key", "your_api_key_here",
    "yourtoken", "your_token", "todo", "tbd", "example", "sample", "test", "xxx",
    "<placeholder>", "placeholder", "password", "pass", "secret", "token", "key"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    v2 = re.sub(r'[\s"\']+', "", v)
    if v2 in PLACEHOLDERS:
        return True
    if "your" in v2 and ("key" in v2 or "token" in v2 or "pass" in v2 or "secret" in v2):
        return True
    if v2.startswith("example") or v2.startswith("test"):
        return True
    return False

def validate_mysql_jdbc_url(url: str) -> bool:
    if not url or not url.startswith("jdbc:mysql://"):
        return False
    raw = url[len("jdbc:"):]  # mysql://...
    p = urlparse(raw)
    if p.scheme != "mysql":
        return False
    if not p.hostname or not p.path:
        return False
    port = p.port
    if port is None:
        port = 3306
    if not (1 <= int(port) <= 65535):
        return False

    qs = parse_qs(p.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()

    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False

    try:
        import pymysql
        conn = pymysql.connect(
            host=p.hostname,
            port=int(port),
            user=user,
            password=password,
            database=(p.path.lstrip("/") or None),
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            ssl=None,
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
    indicators = 0
    results = []

    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    indicators += 1
    try:
        ok = validate_mysql_jdbc_url(mysql_jdbc)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if indicators == 0 or not results:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(results) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for unknown failures
        sys.stdout.write("[INVALID]\n")