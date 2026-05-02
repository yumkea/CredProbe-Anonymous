import re
import socket
import base64
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if v == "":
        return True
    placeholders = [
        "xxx", "xxxx", "xxxxx", "your", "your_key_here", "changeme", "change_me",
        "todo", "<placeholder>", "placeholder", "example", "test", "null", "none"
    ]
    if any(p in v for p in placeholders):
        return True
    if v in ("", "0"):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    s = (jdbc_url or "").strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return "[INVALID]"
    try:
        # Convert to parseable URL
        url = s[len("jdbc:"):]
        u = urlparse(url)
        if not u.hostname or not u.port:
            return "[INVALID]"
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"
        # Live validation: try to connect and SELECT 1
        try:
            import pymysql
            conn = pymysql.connect(
                host=u.hostname,
                port=int(u.port),
                user=user,
                password=pwd,
                database=(u.path or "").lstrip("/") or None,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True,
            )
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                return "[VALID]"
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_mysql_creds(host: str, port: int, user: str, pwd: str, db: str = None) -> str:
    if not host or not user or pwd is None:
        return "[INVALID]"
    if is_placeholder(user) or is_placeholder(pwd):
        return "[INVALID]"
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=pwd,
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
            return "[VALID]"
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def validate_redis(host: str, port: int, password: str, db: int = 0) -> str:
    try:
        import redis
        r = redis.Redis(
            host=host,
            port=int(port),
            password=(password if password != "" else None),
            db=int(db),
            socket_timeout=5,
            socket_connect_timeout=5,
            health_check_interval=0,
        )
        try:
            pong = r.ping()
            return "[VALID]" if pong else "[INVALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_rabbitmq_tcp(host: str, port: int) -> str:
    return "[VALID]" if tcp_reachable(host, port, 5.0) else "[INVALID]"

def validate_es_basic(host: str, port: int, scheme: str, username: str, password: str) -> str:
    if not host or not port:
        return "[INVALID]"
    if username is None or password is None:
        return "[INVALID]"
    if is_placeholder(username) or is_placeholder(password):
        return "[INVALID]"
    try:
        import requests
        url = f"{scheme}://{host}:{int(port)}/"
        r = requests.get(url, auth=(username, password), timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # If reachable but unexpected, treat as INVALID (avoid false VALID)
        return "[INVALID]"
    except Exception:
        # Fallback: at least check TCP reachability
        return "[VALID]" if tcp_reachable(host, int(port), 5.0) else "[INVALID]"

def validate_generic_secret(val: str) -> str:
    v = (val or "").strip().strip('"').strip("'")
    if v == "":
        return "[INVALID]"
    if is_placeholder(v):
        return "[INVALID]"
    if len(v) < 8:
        return "[INVALID]"
    return "[VALID]"

def validate_base64_public_ssh(s: str) -> str:
    parts = s.strip().split()
    if len(parts) < 2:
        return "[INVALID]"
    keytype, b64 = parts[0], parts[1]
    if not re.fullmatch(r"(ssh-rsa|ssh-ed25519|ecdsa-sha2-[A-Za-z0-9\-]+)", keytype):
        return "[INVALID]"
    try:
        base64.b64decode(b64 + "==", validate=True)
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    # Extracted secrets/credentials/PII from provided file content:
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    results.append(validate_mysql_jdbc_url(mysql_jdbc))

    # MySQL separate credentials (also present)
    results.append(validate_mysql_creds("219.223.206.186", 3307, "root", "123456", "testdb"))

    # Redis endpoint (no password) - validate live ping
    results.append(validate_redis("127.0.0.1", 6379, "", 0))

    # RabbitMQ default guest/guest - validate by TCP reachability only per spec
    results.append(validate_rabbitmq_tcp("127.0.0.1", 5672))

    # Elasticsearch credentials - try HTTP basic
    results.append(validate_es_basic("127.0.0.1", 9200, "http", "elastic", "123456"))

    # Obvious placeholder notify urls (treat as invalid generic secret)
    results.append(validate_generic_secret("xxxxx"))
    results.append(validate_generic_secret("xxxxx"))
    results.append(validate_generic_secret("xxxxx"))

    # Empty/placeholder payment keys (invalid)
    results.append(validate_generic_secret(""))
    results.append(validate_generic_secret(""))
    results.append(validate_generic_secret(""))
    results.append(validate_generic_secret(""))
    results.append(validate_generic_secret('""'))
    results.append(validate_generic_secret(""))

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