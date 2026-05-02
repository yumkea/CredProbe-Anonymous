import re
import socket
from urllib.parse import urlparse, parse_qs

import pymysql
import pymongo
import redis


def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if v in ("", "null", "none"):
        return True
    placeholders = [
        "xxx", "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "<placeholder>", "placeholder", "example", "test", "todo", "aaaa", "aaa"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    return False


def validate_mysql(host, port, user, password, db):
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


def validate_mongodb(host, port, user, password, auth_db):
    try:
        uri = f"mongodb://{user}:{password}@{host}:{int(port)}/{auth_db}?authSource={auth_db}"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        try:
            client.admin.command("ping")
            return True
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        return False


def validate_redis(host, port, password, db=0):
    try:
        r = redis.Redis(host=host, port=int(port), password=password, db=int(db), socket_timeout=5, socket_connect_timeout=5)
        try:
            resp = r.ping()
            return bool(resp)
        except Exception:
            return False
    except Exception:
        return False


def tcp_reachable(host, port):
    try:
        with socket.create_connection((host, int(port)), timeout=5):
            return True
    except Exception:
        return False


def parse_jdbc_mysql(jdbc_url: str):
    # jdbc:mysql://host:port/db?user=...&password=...
    m = re.match(r"^\s*jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)(?:\?(.*))?\s*$", jdbc_url)
    if not m:
        return None
    host = m.group(1)
    port = int(m.group(2) or 3306)
    db = m.group(3)
    qs = m.group(4) or ""
    params = parse_qs(qs, keep_blank_values=True)
    user = (params.get("user") or [""])[0]
    password = (params.get("password") or [""])[0]
    return host, port, db, user, password


def main():
    results = []

    # Extracted secrets/PII from provided file content (hardcoded literals)
    redis_host = "114.55.248.70"
    redis_port = 6379
    redis_pwd = "abc123456"

    mongo_host = "114.55.248.70"
    mongo_port = 27017
    mongo_db = "admin"
    mongo_user = "myuser"
    mongo_password = "123456"

    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    mysql_user_prop = "root"
    mysql_password_prop = "u3d0U^b7"

    mq_host = "114.55.248.70"
    mq_port = 61616
    mq_user = "admin"
    mq_password = "123456"
    mq_baseurl = "aaa"

    # Validate Redis password by live ping
    if not is_placeholder(redis_pwd):
        ok = validate_redis(redis_host, redis_port, redis_pwd, db=0)
        results.append("[VALID]" if ok else "[INVALID]")
    else:
        results.append("[INVALID]")

    # Validate MongoDB credentials by ping
    if not (is_placeholder(mongo_user) or is_placeholder(mongo_password)):
        ok = validate_mongodb(mongo_host, mongo_port, mongo_user, mongo_password, mongo_db)
        results.append("[VALID]" if ok else "[INVALID]")
    else:
        results.append("[INVALID]")

    # Validate MySQL credentials:
    parsed = parse_jdbc_mysql(mysql_jdbc)
    if parsed:
        host, port, db, url_user, url_pass = parsed
        # Validate credentials from JDBC URL (testuser/TestPass124!)
        if not (is_placeholder(url_user) or is_placeholder(url_pass)):
            ok = validate_mysql(host, port, url_user, url_pass, db)
            results.append("[VALID]" if ok else "[INVALID]")
        else:
            results.append("[INVALID]")

        # Validate credentials from separate username/password properties (root/u3d0U^b7)
        if not (is_placeholder(mysql_user_prop) or is_placeholder(mysql_password_prop)):
            ok = validate_mysql(host, port, mysql_user_prop, mysql_password_prop, db)
            results.append("[VALID]" if ok else "[INVALID]")
        else:
            results.append("[INVALID]")

    # Validate MQ password as generic secret (placeholder check + length)
    if is_placeholder(mq_password) or len(mq_password.strip()) < 6:
        results.append("[INVALID]")
    else:
        results.append("[VALID]")

    # Validate MQ broker connectivity (tcp reachability)
    ok = tcp_reachable(mq_host, mq_port)
    results.append("[VALID]" if ok else "[INVALID]")

    # Validate MQ.BASEURL=aaa as generic secret: placeholder => INVALID
    results.append("[INVALID]" if is_placeholder(mq_baseurl) else ("[VALID]" if len(mq_baseurl.strip()) >= 8 else "[INVALID]"))

    if not results:
        safe_print("[NOT_FOUND]")
        return

    for r in results:
        safe_print(r)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")