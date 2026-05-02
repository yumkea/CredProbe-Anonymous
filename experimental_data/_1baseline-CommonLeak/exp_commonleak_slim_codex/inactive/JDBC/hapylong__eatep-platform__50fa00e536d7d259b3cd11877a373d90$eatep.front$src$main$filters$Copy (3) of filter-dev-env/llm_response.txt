import re
import base64
import socket
from urllib.parse import urlparse, parse_qs
import pymysql
import pymongo
import redis

def print_label(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(v):
    if v is None:
        return True
    s = str(v).strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "null", "none", "password", "123456"
    }
    return s in placeholders

def validate_generic_secret(value):
    if is_placeholder(value):
        return "[INVALID]"
    return "[VALID]" if len(str(value)) >= 8 else "[INVALID]"

def validate_mysql_jdbc(jdbc_url, username=None, password=None, timeout=5):
    try:
        m = re.match(r"^jdbc:mysql://([^:/?]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip())
        if not m:
            return "[INVALID]"
        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        qs = parse_qs(m.group(4))
        user = username or (qs.get("user", [None])[0])
        pwd = password or (qs.get("password", [None])[0])
        if not user or pwd is None:
            return "[INVALID]"
        conn = pymysql.connect(
            host=host, port=port, user=user, password=pwd, database=db,
            connect_timeout=timeout, read_timeout=timeout, write_timeout=timeout
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return "[VALID]"
        finally:
            conn.close()
    except Exception:
        return "[INVALID]"

def validate_redis_conn(host, port, db, password, timeout=5):
    try:
        r = redis.Redis(
            host=host, port=int(port), db=int(db),
            password=password, socket_connect_timeout=timeout, socket_timeout=timeout
        )
        ok = r.ping()
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_mongo_conn(host, port, database, username, password, timeout=5000):
    try:
        uri = f"mongodb://{username}:{password}@{host}:{port}/{database}"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=timeout, connectTimeoutMS=timeout, socketTimeoutMS=timeout)
        client.admin.command("ping")
        client.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_host_port(host, port, timeout=5):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        redis_host = "114.55.248.70"
        redis_port = 6379
        redis_db = 0
        redis_pwd = "abc123456"
        results.append(validate_redis_conn(redis_host, redis_port, redis_db, redis_pwd))

        mongo_host = "114.55.248.70"
        mongo_port = 27017
        mongo_db = "admin"
        mongo_user = "myuser"
        mongo_pwd = "123456"
        results.append(validate_mongo_conn(mongo_host, mongo_port, mongo_db, mongo_user, mongo_pwd))

        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        results.append(validate_mysql_jdbc(jdbc_url))
        results.append(validate_mysql_jdbc(jdbc_url, username="root", password="u3d0U^b7"))

        mq_url = "tcp://114.55.248.70:61616"
        pu = urlparse(mq_url)
        results.append(validate_host_port(pu.hostname, pu.port or 61616))
        results.append(validate_generic_secret("admin"))
        results.append(validate_generic_secret("123456"))

        if not results:
            print_label("[NOT_FOUND]")
        else:
            for r in results:
                print_label(r if r in ("[VALID]", "[INVALID]") else "[INVALID]")
    except Exception:
        print_label("[INVALID]")