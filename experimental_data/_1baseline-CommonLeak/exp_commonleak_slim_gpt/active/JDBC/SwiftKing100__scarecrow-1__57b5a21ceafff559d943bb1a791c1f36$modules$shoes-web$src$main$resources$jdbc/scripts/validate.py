import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

FILE_TEXT = r"""dbcp.maxIdle=3
dbcp.minIdle=2
dbcp.maxActive=50

shoes.master.jdbc.driver=com.mysql.jdbc.Driver
shoes.master.jdbc.connectionProperties=zeroDateTimeBehavior=convertToNull
shoes.master.jdbc.url=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
shoes.master.jdbc.username=scarecrow
shoes.master.jdbc.password=@3$#@^`)8jL_%~4#*B}#!~
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x+|changeme|change_me|your[_-]?(?:api[_-]?key|key|token|secret|password|passwd|pwd)|todo|tbd|null|none|example|test|dummy|placeholder|<placeholder>)$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if v.lower() in {"password", "passwd", "secret", "token", "apikey", "api_key", "key"}:
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    v = val.strip()
    if is_placeholder(v):
        return False
    return len(v) >= 8

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_connection(host: str, port: int, user: str, password: str, db: str):
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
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
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def parse_properties(text: str):
    props = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        props[k.strip()] = v.strip()
    return props

def parse_jdbc_mysql_url(jdbc_url: str):
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return None
    rest = s[len("jdbc:"):]  # mysql://...
    u = urlparse(rest)
    host = u.hostname
    port = u.port or 3306
    db = (u.path or "").lstrip("/") or None
    qs = parse_qs(u.query or "")
    user = qs.get("user", [None])[0]
    password = qs.get("password", [None])[0]
    if user is not None:
        user = unquote(user)
    if password is not None:
        password = unquote(password)
    return {
        "host": host,
        "port": port,
        "db": db,
        "user": user,
        "password": password,
    }

def main():
    try:
        props = parse_properties(FILE_TEXT)
        results = []

        jdbc_url = props.get("shoes.master.jdbc.url")
        if jdbc_url:
            parsed = parse_jdbc_mysql_url(jdbc_url)
            if parsed and parsed["host"] and parsed["db"] and parsed["user"] is not None and parsed["password"] is not None:
                ok = validate_mysql_connection(parsed["host"], int(parsed["port"]), parsed["user"], parsed["password"], parsed["db"])
                results.append("[VALID]" if ok else "[INVALID]")

        u = props.get("shoes.master.jdbc.username")
        p = props.get("shoes.master.jdbc.password")
        if u is not None:
            results.append("[VALID]" if validate_generic_secret(u) else "[INVALID]")
        if p is not None:
            results.append("[VALID]" if validate_generic_secret(p) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()