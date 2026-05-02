import re
import socket
from urllib.parse import urlparse, parse_qs

try:
    import pymysql
except Exception:
    pymysql = None

try:
    import pymongo
except Exception:
    pymongo = None

try:
    import redis as redis_lib
except Exception:
    redis_lib = None


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_key_here", "your_password",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "example", "sample", "test",
        "password", "pass", "admin", "root"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 16:
            return True
    return False


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def validate_redis(host: str, port: int, password: str, db: int = 0) -> bool:
    if not host or not port:
        return False
    if redis_lib is None:
        return tcp_check(host, port, 5.0)
    try:
        r = redis_lib.Redis(host=host, port=int(port), password=password, db=int(db), socket_timeout=5, socket_connect_timeout=5)
        resp = r.ping()
        return bool(resp)
    except Exception:
        return False


def validate_mongo(host: str, port: int, username: str, password: str, database: str) -> bool:
    if not host or not port:
        return False
    if pymongo is None:
        return tcp_check(host, port, 5.0)
    try:
        uri = f"mongodb://{username}:{password}@{host}:{int(port)}/{database}?authSource={database}"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False


def parse_mysql_jdbc_url(jdbc_url: str):
    if not jdbc_url or "jdbc:mysql://" not in jdbc_url:
        return None
    u = jdbc_url.strip()
    u = u[len("jdbc:"):]  # mysql://...
    parsed = urlparse(u)
    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/") or None
    qs = parse_qs(parsed.query or "")
    user = qs.get("user", [None])[0]
    password = qs.get("password", [None])[0]
    return host, port, db, user, password


def validate_mysql(host: str, port: int, user: str, password: str, db: str = None) -> bool:
    if not host or not port or not user:
        return False
    if pymysql is None:
        return tcp_check(host, port, 5.0)
    try:
        conn = pymysql.connect(host=host, port=int(port), user=user, password=password, database=db, connect_timeout=5, read_timeout=5, write_timeout=5, ssl=None)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False


def validate_generic_secret(val: str) -> bool:
    if val is None:
        return False
    v = str(val).strip()
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    return True


def main():
    found = []

    # Redis credentials
    redis_host = "114.55.248.70"
    redis_port = 6379
    redis_pwd = "abc123456"
    found.append(("redis", (redis_host, redis_port, redis_pwd, 0)))

    # Mongo credentials
    mongo_host = "114.55.248.70"
    mongo_port = 27017
    mongo_db = "admin"
    mongo_user = "myuser"
    mongo_pass = "123456"
    found.append(("mongo", (mongo_host, mongo_port, mongo_user, mongo_pass, mongo_db)))

    # MySQL JDBC URL credentials
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    parsed = parse_mysql_jdbc_url(mysql_jdbc)
    if parsed:
        host, port, db, user, pwd = parsed
        found.append(("mysql", (host, port, user, pwd, db)))

    # MySQL explicit credentials
    mysql_user2 = "root"
    mysql_pass2 = "u3d0U^b7"
    found.append(("generic_secret", mysql_pass2))

    # MQ credentials (generic secret)
    mq_user = "admin"
    mq_pass = "123456"
    found.append(("generic_secret", mq_pass))

    if not found:
        print("[NOT_FOUND]")
        return

    for item in found:
        typ = item[0]
        try:
            if typ == "redis":
                host, port, pwd, db = item[1]
                ok = validate_redis(host, port, pwd, db)
                print("[VALID]" if ok else "[INVALID]")
            elif typ == "mongo":
                host, port, user, pwd, db = item[1]
                ok = validate_mongo(host, port, user, pwd, db)
                print("[VALID]" if ok else "[INVALID]")
            elif typ == "mysql":
                host, port, user, pwd, db = item[1]
                ok = validate_mysql(host, port, user, pwd, db)
                print("[VALID]" if ok else "[INVALID]")
            elif typ == "generic_secret":
                ok = validate_generic_secret(item[1])
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        print("[INVALID]")