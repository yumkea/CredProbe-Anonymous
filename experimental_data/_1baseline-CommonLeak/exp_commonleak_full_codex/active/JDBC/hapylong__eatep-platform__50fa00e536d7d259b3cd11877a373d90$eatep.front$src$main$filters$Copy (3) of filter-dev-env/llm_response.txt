import re
import socket
from urllib.parse import urlparse, parse_qs
import pymysql
import pymongo
import redis

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def check_tcp(host, port, timeout=5):
    try:
        s = socket.create_connection((host, int(port)), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url, username=None, password=None):
    try:
        m = re.match(r"^jdbc:mysql://([^:/?]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip())
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        query = m.group(4)
        qs = parse_qs(query)
        user = (qs.get("user", [None])[0] or username)
        pwd = (qs.get("password", [None])[0] or password)
        if not user or pwd is None:
            return False
        conn = pymysql.connect(host=host, port=port, user=user, password=pwd, database=db, connect_timeout=5, read_timeout=5, write_timeout=5)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def validate_mongo(host, port, db, user, pwd):
    try:
        uri = f"mongodb://{user}:{pwd}@{host}:{port}/{db}"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def validate_redis(host, port, pwd, db=0):
    try:
        r = redis.Redis(host=host, port=int(port), password=pwd, db=int(db), socket_connect_timeout=5, socket_timeout=5)
        return r.ping() is True
    except Exception:
        return False

def validate_generic_secret(value):
    if value is None:
        return False
    v = str(value).strip()
    if len(v) < 8:
        return False
    low = v.lower()
    placeholders = {"xxx", "changeme", "your_key_here", "todo", "<placeholder>", "example", "test", "12345678"}
    if low in placeholders:
        return False
    return True

if __name__ == "__main__":
    try:
        results = []

        redis_host = "114.55.248.70"
        redis_port = 6379
        redis_pwd = "abc123456"
        results.append("[VALID]" if validate_redis(redis_host, redis_port, redis_pwd, 0) else "[INVALID]")

        mongo_host = "114.55.248.70"
        mongo_port = 27017
        mongo_db = "admin"
        mongo_user = "myuser"
        mongo_pwd = "123456"
        results.append("[VALID]" if validate_mongo(mongo_host, mongo_port, mongo_db, mongo_user, mongo_pwd) else "[INVALID]")

        jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        results.append("[VALID]" if validate_mysql_jdbc(jdbc) else "[INVALID]")

        mysql_user2 = "root"
        mysql_pwd2 = "u3d0U^b7"
        # validate host reachability + auth pair using same jdbc host/db
        if validate_mysql_jdbc("jdbc:mysql://219.223.206.186:3307/testdb?user=root&password=u3d0U%5Eb7"):
            results.append("[VALID]")
        else:
            # fallback raw secret quality check when live auth fails
            results.append("[INVALID]" if validate_generic_secret(mysql_pwd2) else "[INVALID]")

        mq_host = "114.55.248.70"
        mq_port = 61616
        results.append("[VALID]" if check_tcp(mq_host, mq_port, 5) else "[INVALID]")

        mq_user = "admin"
        mq_pwd = "123456"
        results.append("[VALID]" if (validate_generic_secret(mq_user) and validate_generic_secret(mq_pwd)) else "[INVALID]")

        if not results:
            safe_print("[NOT_FOUND]")
        else:
            for r in results:
                safe_print(r)
    except Exception:
        safe_print("[INVALID]")