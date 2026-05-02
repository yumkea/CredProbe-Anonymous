import socket
import re
from urllib.parse import urlparse, parse_qs
import pymysql
import pymongo
import redis

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {"xxx", "changeme", "todo", "example", "test", "your_key_here", "<placeholder>", "placeholder", "aaaa", "aaa"}
    return s in placeholders or s.startswith("your_")

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip())
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        qs = parse_qs(m.group(4), keep_blank_values=True)
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        conn = pymysql.connect(host=host, port=port, user=user, password=password, database=db, connect_timeout=5, read_timeout=5, write_timeout=5)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def validate_mysql_host_user_pass(host, port, user, password, db="testdb"):
    try:
        conn = pymysql.connect(host=host, port=port, user=user, password=password, database=db, connect_timeout=5, read_timeout=5, write_timeout=5)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def validate_redis(host, port, pwd, db=0):
    try:
        r = redis.Redis(host=host, port=port, password=pwd, db=db, socket_connect_timeout=5, socket_timeout=5)
        return bool(r.ping())
    except Exception:
        return False

def validate_mongo(host, port, user, pwd, database):
    try:
        uri = f"mongodb://{user}:{pwd}@{host}:{port}/{database}"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def validate_tcp(host, port):
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []

    # Redis credential
    redis_ok = validate_redis("114.55.248.70", 6379, "abc123456", 0)
    results.append("[VALID]" if redis_ok else "[INVALID]")

    # Mongo credential
    mongo_ok = validate_mongo("114.55.248.70", 27017, "myuser", "123456", "admin")
    results.append("[VALID]" if mongo_ok else "[INVALID]")

    # MySQL JDBC URL credential
    mysql_jdbc_ok = validate_mysql_jdbc("jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!")
    results.append("[VALID]" if mysql_jdbc_ok else "[INVALID]")

    # MySQL username/password pair
    mysql_up_ok = validate_mysql_host_user_pass("219.223.206.186", 3307, "root", "u3d0U^b7", "testdb")
    results.append("[VALID]" if mysql_up_ok else "[INVALID]")

    # MQ credentials (generic secret validation + reachability)
    mq_host_reachable = validate_tcp("114.55.248.70", 61616)
    mq_user_valid = (not is_placeholder("admin")) and len("admin") >= 3
    mq_pass_valid = (not is_placeholder("123456")) and len("123456") >= 6
    mq_ok = mq_host_reachable and mq_user_valid and mq_pass_valid
    results.append("[VALID]" if mq_ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)