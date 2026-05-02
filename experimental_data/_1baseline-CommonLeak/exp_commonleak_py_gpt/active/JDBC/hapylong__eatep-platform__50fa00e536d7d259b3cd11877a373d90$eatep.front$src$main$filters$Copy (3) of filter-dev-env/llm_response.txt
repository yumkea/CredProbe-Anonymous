import re
import socket
from urllib.parse import urlparse, parse_qs

import pymysql
import pymongo
import redis


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "yourkey", "your_api_key", "yourapikey",
        "your_password", "yourpass", "password", "passwd", "pwd", "secret", "token",
        "<placeholder>", "placeholder", "todo", "fixme", "example", "test", "sample",
        "null", "none", "na", "n/a", "aaa", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 24:
            return True
    return False


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql(host: str, port: int, user: str, password: str, db: str = None) -> bool:
    try:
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
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False


def validate_mongodb(host: str, port: int, user: str, password: str, auth_db: str = "admin") -> bool:
    try:
        uri = f"mongodb://{user}:{password}@{host}:{int(port)}/?authSource={auth_db}"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        try:
            client.admin.command("ping")
            return True
        finally:
            client.close()
    except Exception:
        return False


def validate_redis(host: str, port: int, password: str, db: int = 0) -> bool:
    try:
        r = redis.Redis(host=host, port=int(port), password=password, db=int(db), socket_connect_timeout=5, socket_timeout=5)
        return bool(r.ping())
    except Exception:
        return False


def parse_jdbc_mysql(jdbc_url: str):
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return None
    u = s[len("jdbc:"):]
    parsed = urlparse(u)
    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/") or None
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user", [None])[0] or None)
    pwd = (qs.get("password", [None])[0] or None)
    return host, port, db, user, pwd


def main():
    results = []

    # Extracted from file content (hardcoded literals)
    redis_host = "114.55.248.70"
    redis_port = 6379
    redis_pwd = "abc123456"
    redis_db0 = 0

    mongo_host = "114.55.248.70"
    mongo_port = 27017
    mongo_db = "admin"
    mongo_user = "myuser"
    mongo_password = "123456"

    jdbc_mysql_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    mysql_user_prop = "root"
    mysql_password_prop = "u3d0U^b7"

    mq_user = "admin"
    mq_password = "123456"

    # Validate Redis credentials via PING (auth)
    try:
        ok = validate_redis(redis_host, redis_port, redis_pwd, redis_db0)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Validate MongoDB credentials via ping
    try:
        ok = validate_mongodb(mongo_host, mongo_port, mongo_user, mongo_password, auth_db=mongo_db)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Validate MySQL: attempt with jdbc URL user/pass first (more specific), then fallback to prop user/pass
    try:
        parsed = parse_jdbc_mysql(jdbc_mysql_url)
        ok = False
        if parsed:
            host, port, db, u, p = parsed
            if u and p and not is_placeholder(p):
                ok = validate_mysql(host, port, u, p, db=db)
        if not ok:
            # Try property username/password against same host/port/db from JDBC
            if parsed:
                host, port, db, _, _ = parsed
                if mysql_user_prop and mysql_password_prop and not is_placeholder(mysql_password_prop):
                    ok = validate_mysql(host, port, mysql_user_prop, mysql_password_prop, db=db)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Validate MQ password as generic secret (format / placeholder check only)
    try:
        if mq_password and len(mq_password.strip()) >= 6 and not is_placeholder(mq_password):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, output INVALID and exit 0
        print("[INVALID]")