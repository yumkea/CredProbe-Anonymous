import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your-api-key-here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "pass", "password", "admin", "root", "null", "none", "na", "n/a"
    }
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    if re.fullmatch(r"x+", v or "") is not None:
        return True
    return False

def validate_generic_secret(value: str) -> bool:
    if not value or not value.strip():
        return False
    if is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def mysql_connect_validate(host: str, port: int, user: str, password: str, db: str = None, timeout: int = 5) -> bool:
    try:
        import pymysql
        conn = pymysql.connect(
            host=host, port=int(port), user=user, password=password, database=db,
            connect_timeout=timeout, read_timeout=timeout, write_timeout=timeout,
            autocommit=True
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

def mongo_validate(host: str, port: int, username: str, password: str, auth_db: str = "admin", timeout_ms: int = 5000) -> bool:
    try:
        from pymongo import MongoClient
        uri = f"mongodb://{username}:{password}@{host}:{int(port)}/{auth_db}"
        client = MongoClient(uri, serverSelectionTimeoutMS=timeout_ms, connectTimeoutMS=timeout_ms, socketTimeoutMS=timeout_ms)
        try:
            client.admin.command("ping")
            return True
        finally:
            client.close()
    except Exception:
        return False

def redis_validate(host: str, port: int, password: str, db: int = 0, timeout: float = 5.0) -> bool:
    try:
        import redis
        r = redis.Redis(host=host, port=int(port), password=password, db=int(db), socket_connect_timeout=timeout, socket_timeout=timeout)
        return r.ping() is True
    except Exception:
        return False

def parse_jdbc_mysql_url(jdbc_url: str):
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return None
    u = s[len("jdbc:"):]
    pu = urlparse(u)
    host = pu.hostname
    port = pu.port or 3306
    db = (pu.path or "").lstrip("/") or None
    qs = parse_qs(pu.query or "")
    user = (qs.get("user", [None])[0]) if qs else None
    password = (qs.get("password", [None])[0]) if qs else None
    return host, port, db, user, password

def main():
    findings = []

    # Extracted secrets/credentials from provided file content (embedded as literals)
    redis_host = "114.55.248.70"
    redis_port = 6379
    redis_pwd = "abc123456"
    findings.append(("redis", (redis_host, redis_port, redis_pwd)))

    mongodb_host = "114.55.248.70"
    mongodb_port = 27017
    mongodb_db = "admin"
    mongodb_user = "myuser"
    mongodb_pass = "123456"
    findings.append(("mongo", (mongodb_host, mongodb_port, mongodb_user, mongodb_pass, mongodb_db)))

    jdbc_urls = [
        "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!",
        "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!",
        "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!",
    ]
    mysql_user_override = "root"
    mysql_pass_override = "u3d0U^b7"
    for ju in jdbc_urls:
        findings.append(("mysql_jdbc", (ju, mysql_user_override, mysql_pass_override)))

    mq_broker = "tcp://114.55.248.70:61616"
    mq_user = "admin"
    mq_pass = "123456"
    findings.append(("mq_generic", (mq_broker, mq_user, mq_pass)))

    outputs = []

    for kind, data in findings:
        try:
            if kind == "redis":
                host, port, pwd = data
                ok = redis_validate(host, port, pwd, db=0, timeout=5.0)
                outputs.append("[VALID]" if ok else "[INVALID]")
            elif kind == "mongo":
                host, port, user, pwd, auth_db = data
                ok = mongo_validate(host, port, user, pwd, auth_db=auth_db, timeout_ms=5000)
                outputs.append("[VALID]" if ok else "[INVALID]")
            elif kind == "mysql_jdbc":
                ju, user_over, pass_over = data
                parsed = parse_jdbc_mysql_url(ju)
                if not parsed:
                    outputs.append("[INVALID]")
                    continue
                host, port, db, user_qs, pass_qs = parsed

                # Validate both URL-embedded credentials and the explicit properties credentials
                ok1 = False
                if user_qs and pass_qs and not is_placeholder(user_qs) and not is_placeholder(pass_qs):
                    ok1 = mysql_connect_validate(host, port, user_qs, pass_qs, db=db, timeout=5)
                outputs.append("[VALID]" if ok1 else "[INVALID]")

                ok2 = False
                if user_over and pass_over and not is_placeholder(user_over) and not is_placeholder(pass_over):
                    ok2 = mysql_connect_validate(host, port, user_over, pass_over, db=db, timeout=5)
                outputs.append("[VALID]" if ok2 else "[INVALID]")
            elif kind == "mq_generic":
                broker, user, pwd = data
                pu = urlparse(broker)
                host = pu.hostname
                port = pu.port
                ok_net = bool(host) and bool(port) and tcp_check(host, port, timeout=5.0)
                ok_secret = validate_generic_secret(pwd)
                # For MQ, we can only do TCP reachability + non-placeholder credential check
                outputs.append("[VALID]" if (ok_net and ok_secret and not is_placeholder(user)) else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID to keep exit code 0
        print("[INVALID]")