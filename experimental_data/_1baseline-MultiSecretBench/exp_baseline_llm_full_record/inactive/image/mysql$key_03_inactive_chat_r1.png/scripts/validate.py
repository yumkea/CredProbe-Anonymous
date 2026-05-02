import re
import sys
from urllib.parse import urlparse, parse_qs

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "sample", "dummy", "xxx", "xxxx", "<placeholder>",
        "<your", "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = (parsed.path or "").lstrip("/") or None
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [None])[0] or qs.get("username", [None])[0])
        password = (qs.get("password", [None])[0] or qs.get("passwd", [None])[0])

        if not host or not dbname or not user or password is None:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False

        import pymysql
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=dbname,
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
                return row is not None and row[0] == 1
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def find_mysql_jdbc_urls(text: str):
    # Prefer under-reporting: require jdbc:mysql:// and password query parameter present
    pattern = re.compile(r"jdbc:mysql://[^\s\"']+")
    candidates = pattern.findall(text)
    out = []
    for c in candidates:
        if "password=" in c and ("user=" in c or "username=" in c):
            out.append(c)
    return out

def main():
    try:
        file_text = (
            "Mina\n"
            "M\n"
            "Morning team, I am checking the release artifacts.\n"
            "Leo\n"
            "I am in the bridge and watching the logs.\n"
            "I am updating the rollout checklist now.\n"
            "Posting the MySQL JDBC URL here so we can verify the integration:\n"
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!\n"
            "Mina\n"
            "M\n"
            "I see it. Marking this sample as inactive for QA labeling.\n"
            "Leo\n"
            "Leave it for the screenshot set and then rotate it.\n"
        )

        found_any = False
        results = []

        mysql_jdbc_urls = find_mysql_jdbc_urls(file_text)
        for u in mysql_jdbc_urls:
            found_any = True
            ok = validate_mysql_jdbc_url(u, timeout=5.0)
            results.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not raise; output INVALID per requirements for any unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()