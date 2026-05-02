import re
import socket
import sys
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "change-me",
        "your_key_here", "your-api-key", "yourapikey", "your_api_key",
        "your_password", "yourpassword",
        "todo", "tbd",
        "<placeholder>", "{placeholder}",
        "example", "sample", "test",
        "xxx", "xxxx", "12345678", "password", "passwd", "admin",
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_generic_secret(value: str, min_len: int = 8) -> bool:
    if value is None:
        return False
    v = value.strip()
    if len(v) < min_len:
        return False
    if is_placeholder(v):
        return False
    return True

def validate_redis(ip: str, port: int, password: str, db: int = 0, timeout: float = 5.0) -> bool:
    try:
        import redis  # type: ignore
        r = redis.Redis(host=ip, port=port, password=password, db=db, socket_connect_timeout=timeout, socket_timeout=timeout)
        resp = r.ping()
        return bool(resp)
    except Exception:
        return False

def validate_mongo(host: str, port: int, username: str, password: str, auth_db: str = "admin", timeout_ms: int = 5000) -> bool:
    try:
        from pymongo import MongoClient  # type: ignore
        uri = f"mongodb://{username}:{password}@{host}:{port}/?authSource={auth_db}"
        client = MongoClient(uri, serverSelectionTimeoutMS=timeout_ms, connectTimeoutMS=timeout_ms, socketTimeoutMS=timeout_ms)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url: str, username: str, password: str, timeout: int = 5) -> bool:
    try:
        import pymysql  # type: ignore
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = (parsed.path or "").lstrip("/") or None
        q = parse_qs(parsed.query or "")
        q_user = (q.get("user", [None])[0] or "")
        q_pass = (q.get("password", [None])[0] or "")

        user = username.strip() if username else q_user
        pwd = password.strip() if password else q_pass

        if not host or not user:
            return False

        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=pwd,
            database=dbname,
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.Cursor,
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

def validate_mq_basic(user: str, password: str) -> bool:
    # Only format / placeholder checks (no broker API required)
    if not validate_generic_secret(user, min_len=1):
        return False
    if not validate_generic_secret(password, min_len=4):
        return False
    return True

def validate_host_port_connectivity(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    findings = []

    # Redis credentials
    redis_ip = "114.55.248.70"
    redis_port = 6379
    redis_pwd = "abc123456"
    # Validate via PING
    findings.append(validate_redis(redis_ip, redis_port, redis_pwd, db=0))

    # Mongo credentials
    mongo_host = "114.55.248.70"
    mongo_port = 27017
    mongo_db = "admin"
    mongo_user = "myuser"
    mongo_pass = "123456"
    findings.append(validate_mongo(mongo_host, mongo_port, mongo_user, mongo_pass, auth_db=mongo_db))

    # MySQL JDBC URL includes credentials, plus separate username/password properties
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    mysql_user = "root"
    mysql_pass = "u3d0U^b7"
    findings.append(validate_mysql_jdbc(mysql_jdbc, mysql_user, mysql_pass))

    # MQ username/password (format validation only; cannot reliably verify without protocol/API)
    mq_user = "admin"
    mq_password = "123456"
    findings.append(validate_mq_basic(mq_user, mq_password))

    # Also validate broker reachable (optional additional live signal, but counts as another finding only if credentials found)
    mq_broker_host = "114.55.248.70"
    mq_broker_port = 61616
    findings.append(validate_host_port_connectivity(mq_broker_host, mq_broker_port))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for ok in findings:
        safe_print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for safety
        safe_print("[INVALID]")
        sys.exit(0)
    sys.exit(0)