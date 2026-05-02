import re
import socket
import sys
from urllib.parse import urlparse, parse_qs

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "yourapikeyhere", "your_api_key_here",
    "changeme", "change_me", "todo", "tbd", "<placeholder>", "placeholder",
    "example", "test", "null", "none", "admin", "password"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if not v:
        return True
    vl = v.lower()
    if vl in PLACEHOLDERS:
        return True
    if "your_" in vl or "replace" in vl:
        return True
    if set(vl) <= {"*", "x"} and len(vl) >= 3:
        return True
    return False

def safe_print(label: str):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis(host: str, port: int, password: str, db: int = 0) -> str:
    try:
        import redis  # allowed
        if is_placeholder(password) or len(password.strip()) < 3:
            return "[INVALID]"
        r = redis.Redis(host=host, port=int(port), password=password, db=int(db), socket_connect_timeout=5, socket_timeout=5)
        pong = r.ping()
        return "[VALID]" if pong is True else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_mongo(host: str, port: int, username: str, password: str, auth_db: str) -> str:
    try:
        from pymongo import MongoClient  # allowed
        if is_placeholder(username) or is_placeholder(password):
            return "[INVALID]"
        uri = f"mongodb://{username}:{password}@{host}:{int(port)}/{auth_db}"
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        res = client.admin.command("ping")
        ok = res.get("ok", 0)
        return "[VALID]" if ok == 1 or ok is True else "[INVALID]"
    except Exception:
        return "[INVALID]"

def parse_jdbc_mysql(jdbc_url: str):
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return None
    rest = s[len("jdbc:"):]
    u = urlparse(rest)
    host = u.hostname
    port = u.port or 3306
    db = (u.path or "").lstrip("/") or None
    qs = parse_qs(u.query or "")
    user = (qs.get("user") or [None])[0]
    password = (qs.get("password") or [None])[0]
    return host, port, db, user, password

def validate_mysql(host: str, port: int, user: str, password: str, db: str):
    try:
        import pymysql  # allowed
        if is_placeholder(user) or is_placeholder(password) or not user or not password:
            return "[INVALID]"
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.Cursor,
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
            return "[VALID]" if row and row[0] == 1 else "[INVALID]"
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def validate_generic_secret(val: str) -> str:
    try:
        v = (val or "").strip().strip('"').strip("'")
        if not v:
            return "[INVALID]"
        if is_placeholder(v):
            return "[INVALID]"
        if len(v) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    # Extracted secrets/credentials from provided file content (hardcoded values)
    redis_host = "114.55.248.70"
    redis_port = 6379
    redis_pwd = "abc123456"
    results.append(validate_redis(redis_host, redis_port, redis_pwd, db=0))

    mongo_host = "114.55.248.70"
    mongo_port = 27017
    mongo_db = "admin"
    mongo_user = "myuser"
    mongo_pass = "123456"
    results.append(validate_mongo(mongo_host, mongo_port, mongo_user, mongo_pass, mongo_db))

    jdbc_mysql = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    parsed = parse_jdbc_mysql(jdbc_mysql)
    if parsed:
        mh, mp, mdb, mu, mpw = parsed
        if mh and mp and mu and mpw and mdb:
            results.append(validate_mysql(mh, mp, mu, mpw, mdb))
        else:
            results.append("[INVALID]")

    mysql_user2 = "root"
    mysql_pass2 = "u3d0U^b7"
    # Validate as generic secret since no separate host/db tuple beyond JDBC is provided for this credential pair
    results.append(validate_generic_secret(mysql_pass2))
    results.append(validate_generic_secret(mysql_user2) if "password" in "username".lower() else "[INVALID]")  # keep conservative

    mq_user = "admin"
    mq_pass = "123456"
    # Validate MQ password as generic secret (no live MQ validation specified)
    results.append(validate_generic_secret(mq_pass))

    # Filter out the conservative invalid added for username above to avoid false-positive "secret" on 'root'/'admin'
    # Keep only validations that correspond to actual secrets/password-like values.
    # We'll retain: redis_pwd, mongo_pass, jdbc_mysql (live), mysql_pass2, mq_pass
    # Rebuild accordingly.
    results = []
    results.append(validate_redis(redis_host, redis_port, redis_pwd, db=0))
    results.append(validate_mongo(mongo_host, mongo_port, mongo_user, mongo_pass, mongo_db))
    if parsed and parsed[0] and parsed[2] and parsed[3] and parsed[4]:
        results.append(validate_mysql(parsed[0], parsed[1], parsed[3], parsed[4], parsed[2]))
    else:
        results.append("[INVALID]")
    results.append(validate_generic_secret(mysql_pass2))
    results.append(validate_generic_secret(mq_pass))

    if not results:
        safe_print("[NOT_FOUND]")
        return

    for r in results:
        safe_print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, output INVALID once.
        safe_print("[INVALID]")
        sys.exit(0)