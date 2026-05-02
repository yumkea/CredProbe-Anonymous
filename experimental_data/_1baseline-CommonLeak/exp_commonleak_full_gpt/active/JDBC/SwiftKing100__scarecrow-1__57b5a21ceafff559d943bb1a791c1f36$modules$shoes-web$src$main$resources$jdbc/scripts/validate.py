import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

FILE_TEXT = r"""
dbcp.maxIdle=3
dbcp.minIdle=2
dbcp.maxActive=50

shoes.master.jdbc.driver=com.mysql.jdbc.Driver
shoes.master.jdbc.connectionProperties=zeroDateTimeBehavior=convertToNull
shoes.master.jdbc.url=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
shoes.master.jdbc.username=scarecrow
shoes.master.jdbc.password=@3$#@^`)8jL_%~4#*B}#!~
""".strip("\n")

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "yourpassword", "your_pass", "yourpass",
    "your_key_here", "your_api_key_here", "yourapikeyhere", "your_token_here",
    "todo", "tbd", "example", "test", "xxx", "xxxxx", "<placeholder>", "placeholder",
    "password", "passwd", "pwd", "secret", "token", "key", "admin"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[xX\*]{3,}", v):
        return True
    if "your_" in low or "replace" in low:
        return True
    return False

def validate_generic_secret(value: str) -> bool:
    if is_placeholder(value):
        return False
    v = value.strip()
    return len(v) >= 8

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def parse_properties(text: str):
    props = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("!"):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            props[k.strip()] = v.strip()
    return props

def parse_jdbc_mysql_url(jdbc_url: str):
    # Example: jdbc:mysql://host:port/db?user=u&password=p
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return None
    without_prefix = s[len("jdbc:"):]  # mysql://...
    u = urlparse(without_prefix)
    host = u.hostname
    port = u.port or 3306
    db = (u.path or "").lstrip("/") if u.path else ""
    q = parse_qs(u.query or "")
    user = unquote(q.get("user", [""])[0]) if "user" in q else ""
    password = unquote(q.get("password", [""])[0]) if "password" in q else ""
    return {
        "host": host,
        "port": port,
        "db": db,
        "user": user,
        "password": password
    }

def validate_mysql_live(host: str, port: int, user: str, password: str, db: str = "", timeout: float = 5.0) -> bool:
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db if db else None,
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    results = []
    props = parse_properties(FILE_TEXT)

    jdbc_url = props.get("shoes.master.jdbc.url", "")
    jdbc_user = props.get("shoes.master.jdbc.username", "")
    jdbc_pass = props.get("shoes.master.jdbc.password", "")

    # Detect MySQL JDBC URL credential
    if jdbc_url:
        info = parse_jdbc_mysql_url(jdbc_url)
        if info and info.get("host") and info.get("port"):
            host = info["host"]
            port = int(info["port"])
            url_user = info.get("user", "")
            url_pass = info.get("password", "")
            db = info.get("db", "")

            if url_user and url_pass and not (is_placeholder(url_user) or is_placeholder(url_pass)):
                # Live validate against MySQL
                ok = validate_mysql_live(host, port, url_user, url_pass, db=db)
                results.append("[VALID]" if ok else "[INVALID]")
            else:
                # If URL contains placeholders/missing, treat as invalid secret presence
                if url_user or url_pass:
                    results.append("[INVALID]")

            # Also treat host:port as a database endpoint and check reachability if credentials exist elsewhere
            if jdbc_user and jdbc_pass and not (is_placeholder(jdbc_user) or is_placeholder(jdbc_pass)):
                # Prefer true MySQL auth check; if it fails, do not also mark reachable as VALID.
                # We validate only credentials, not endpoint alone.
                ok = validate_mysql_live(host, port, jdbc_user, jdbc_pass, db=db)
                results.append("[VALID]" if ok else "[INVALID]")
            else:
                if jdbc_user or jdbc_pass:
                    results.append("[INVALID]")

    # Generic secret validation for explicit password fields (as additional findings only if not duplicates)
    # To avoid over-reporting, only validate if present and not obviously tied to a validated DB credential already.
    if jdbc_pass and validate_generic_secret(jdbc_pass):
        # If we already produced a result for the DB credential line above (likely), skip duplicate generic.
        pass
    elif jdbc_pass:
        # Placeholder/too short
        # Avoid duplicates unless no DB validation happened
        if not results:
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
        # Must not crash; treat as invalid finding if something was detected, otherwise NOT_FOUND
        try:
            if FILE_TEXT.strip():
                print("[INVALID]")
            else:
                print("[NOT_FOUND]")
        except Exception:
            print("[NOT_FOUND]")