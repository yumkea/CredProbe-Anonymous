import re
import socket
from urllib.parse import urlparse, parse_qs
import pymysql
import pymongo
import redis

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", "password", "passwd", "apikey"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_generic_secret(value):
    if not value or is_placeholder(value):
        return False
    return len(value.strip()) >= 6

def validate_mysql_jdbc(jdbc_url, user_fallback=None, pass_fallback=None):
    try:
        u = jdbc_url.strip()
        if not u.startswith("jdbc:mysql://"):
            return False
        core = u[len("jdbc:"):]
        p = urlparse(core)
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "/").lstrip("/") or None
        qs = parse_qs(p.query or "")
        user = (qs.get("user", [None])[0] or user_fallback)
        pwd = (qs.get("password", [None])[0] or pass_fallback)
        if not host or not user or pwd is None:
            return False
        conn = pymysql.connect(host=host, port=port, user=user, password=pwd, database=db, connect_timeout=5, read_timeout=5, write_timeout=5, autocommit=True)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            conn.close()
    except Exception:
        return False

def validate_mongo(host, port, user, password, db):
    try:
        uri = f"mongodb://{user}:{password}@{host}:{port}/{db}"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def validate_redis(host, port, password, db=0):
    try:
        r = redis.Redis(host=host, port=port, password=password, db=db, socket_connect_timeout=5, socket_timeout=5)
        pong = r.ping()
        return bool(pong)
    except Exception:
        return False

def validate_tcp(host, port):
    try:
        with socket.create_connection((host, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    results = []

    redis_host = "114.55.248.70"
    redis_port = 6379
    redis_pwd = "abc123456"
    if validate_generic_secret(redis_pwd):
        results.append("[VALID]" if validate_redis(redis_host, redis_port, redis_pwd, 0) else "[INVALID]")

    mongo_host = "114.55.248.70"
    mongo_port = 27017
    mongo_db = "admin"
    mongo_user = "myuser"
    mongo_pwd = "123456"
    if validate_generic_secret(mongo_pwd):
        results.append("[VALID]" if validate_mongo(mongo_host, mongo_port, mongo_user, mongo_pwd, mongo_db) else "[INVALID]")

    mysql_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    mysql_user = "root"
    mysql_pwd = "u3d0U^b7"
    if validate_generic_secret(mysql_pwd):
        results.append("[VALID]" if validate_mysql_jdbc(mysql_url, mysql_user, mysql_pwd) else "[INVALID]")

    mq_user = "admin"
    mq_pwd = "123456"
    mq_host = "114.55.248.70"
    mq_port = 61616
    if validate_generic_secret(mq_pwd):
        auth_ok = validate_generic_secret(mq_user) and validate_generic_secret(mq_pwd)
        net_ok = validate_tcp(mq_host, mq_port)
        results.append("[VALID]" if (auth_ok and net_ok) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")