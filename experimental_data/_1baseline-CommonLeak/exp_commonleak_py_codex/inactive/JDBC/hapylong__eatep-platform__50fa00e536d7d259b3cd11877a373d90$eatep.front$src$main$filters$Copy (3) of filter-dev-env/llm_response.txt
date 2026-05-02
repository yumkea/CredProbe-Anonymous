import re
import socket
from urllib.parse import urlparse, parse_qs
import pymysql
import pymongo
import redis

def validate_redis(host, port, password, db=0, timeout=5):
    try:
        r = redis.Redis(host=host, port=port, db=db, password=password, socket_connect_timeout=timeout, socket_timeout=timeout)
        ok = r.ping()
        return ok is True
    except Exception:
        return False

def validate_mongo(host, port, username, password, database="admin", timeout=5000):
    try:
        uri = f"mongodb://{username}:{password}@{host}:{port}/{database}"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=timeout, connectTimeoutMS=timeout, socketTimeoutMS=timeout)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url, timeout=5):
    try:
        raw = jdbc_url.replace("jdbc:mysql://", "mysql://", 1)
        p = urlparse(raw)
        q = parse_qs(p.query)
        user = q.get("user", [None])[0]
        password = q.get("password", [None])[0]
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/") or None
        if not (user and password and host and db):
            return False
        conn = pymysql.connect(host=host, port=port, user=user, password=password, database=db, connect_timeout=timeout, read_timeout=timeout, write_timeout=timeout)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def validate_mysql_direct(host, port, user, password, db, timeout=5):
    try:
        conn = pymysql.connect(host=host, port=port, user=user, password=password, database=db, connect_timeout=timeout, read_timeout=timeout, write_timeout=timeout)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def validate_tcp(host, port, timeout=5):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        redis_ok = validate_redis("114.55.248.70", 6379, "abc123456", 0, 5)
        results.append("[VALID]" if redis_ok else "[INVALID]")

        mongo_ok = validate_mongo("114.55.248.70", 27017, "myuser", "123456", "admin", 5000)
        results.append("[VALID]" if mongo_ok else "[INVALID]")

        mysql_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        mysql_url_ok = validate_mysql_jdbc_url(mysql_url, 5)
        results.append("[VALID]" if mysql_url_ok else "[INVALID]")

        mysql_direct_ok = validate_mysql_direct("219.223.206.186", 3307, "root", "u3d0U^b7", "testdb", 5)
        results.append("[VALID]" if mysql_direct_ok else "[INVALID]")

        mq_tcp_ok = validate_tcp("114.55.248.70", 61616, 5)
        results.append("[VALID]" if mq_tcp_ok else "[INVALID]")

        for r in results:
            print(r)
    except Exception:
        if not results:
            print("[INVALID]")
        else:
            for _ in results:
                print("[INVALID]")