import socket
import re
from urllib.parse import urlparse, parse_qs
import pymysql
import pymongo
import redis

def validate_mysql_jdbc(jdbc_url, fallback_user=None, fallback_password=None):
    try:
        m = re.match(r'^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$', jdbc_url.strip(), re.IGNORECASE)
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        q = parse_qs(m.group(4), keep_blank_values=True)
        user = (q.get("user", [None])[0] or fallback_user)
        password = (q.get("password", [None])[0] or fallback_password)
        if not user or password is None:
            return False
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

def validate_redis_conn(host, port, password=None, db=0):
    try:
        r = redis.Redis(host=host, port=port, password=password, db=db, socket_connect_timeout=5, socket_timeout=5)
        return bool(r.ping())
    except Exception:
        return False

def validate_mongo_conn(host, port, username=None, password=None, database="admin"):
    try:
        uri = f"mongodb://{host}:{port}/"
        client = pymongo.MongoClient(uri, username=username, password=password, authSource=database, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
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

    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    mysql_ok = validate_mysql_jdbc(mysql_jdbc)
    results.append("[VALID]" if mysql_ok else "[INVALID]")

    redis_ok = validate_redis_conn("114.55.248.70", 6379, password="abc123456", db=0)
    results.append("[VALID]" if redis_ok else "[INVALID]")

    mongo_ok = validate_mongo_conn("114.55.248.70", 27017, username="myuser", password="123456", database="admin")
    results.append("[VALID]" if mongo_ok else "[INVALID]")

    mq_ok = validate_tcp("114.55.248.70", 61616)
    results.append("[VALID]" if mq_ok else "[INVALID]")

    # Generic secret-like values present in file
    for v in ["u3d0U^b7", "abc123456", "123456", "TestPass123!"]:
        if len(v) >= 8 and v.lower() not in {"changeme", "your_key_here", "xxx", "todo", "example", "test"}:
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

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