import re, sys
from urllib.parse import urlparse, parse_qs, unquote

try:
    import pymysql
except Exception:
    pymysql = None

PLACEHOLDERS = {
    "", "null", "none", "nil", "changeme", "change_me", "password", "pass", "passwd",
    "secret", "token", "key", "your_key_here", "your-api-key", "your_api_key",
    "<placeholder>", "placeholder", "example", "test", "todo", "xxx", "xxxx", "123456"
}

CONTENT = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="inactive"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

def is_placeholder(s: str) -> bool:
    t = (s or "").strip().strip('"').strip("'").lower()
    if t in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", t or ""):
        return True
    if "your_" in t and ("key" in t or "token" in t or "secret" in t or "password" in t):
        return True
    return False

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    if pymysql is None:
        return False
    u = jdbc_url[len("jdbc:"):]
    parsed = urlparse(u)
    if parsed.scheme != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/") or None
    qs = parse_qs(parsed.query or "")
    user = qs.get("user", [None])[0]
    password = qs.get("password", [None])[0]
    if user is None or password is None:
        return False
    user = unquote(user)
    password = unquote(password)
    if is_placeholder(user) or is_placeholder(password):
        return False
    try:
        conn = pymysql.connect(
            host=host, port=port, user=user, password=password, database=db,
            connect_timeout=5, read_timeout=5, write_timeout=5, autocommit=True
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def extract_mysql_jdbc_urls(text: str):
    urls = []
    for m in re.finditer(r'jdbc:mysql://[^\s"\'`<>]+', text):
        urls.append(m.group(0))
    for m in re.finditer(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text):
        v = m.group(1).strip()
        if v.startswith("jdbc:mysql://"):
            urls.append(v)
    dedup = []
    seen = set()
    for u in urls:
        if u not in seen:
            seen.add(u)
            dedup.append(u)
    return dedup

def main():
    found_any = False
    urls = extract_mysql_jdbc_urls(CONTENT)
    for u in urls:
        found_any = True
        try:
            ok = validate_mysql_jdbc(u)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")
    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)