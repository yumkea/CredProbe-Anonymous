import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    if s == "":
        return True
    placeholders = {
        "xxx", "xxxx", "xxxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "null", "none", "nil"
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_mysql_jdbc(url: str):
    # jdbc:mysql://host:port/db?user=...&password=...
    m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$", url.strip())
    if not m:
        return False
    host, port, db, q = m.groups()
    port = int(port) if port else 3306
    params = parse_qs(q)
    user = params.get("user", [""])[0]
    pwd = params.get("password", [""])[0]
    if not host or not db or not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(v: str):
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 3

if __name__ == "__main__":
    results = []
    try:
        # Extracted from provided file content
        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        mysql_username = "root"
        mysql_password = "123456"
        rabbit_username = "guest"
        rabbit_password = "guest"
        es_username = "elastic"
        es_password = "123456"

        # 1) MySQL JDBC credential
        results.append("[VALID]" if validate_mysql_jdbc(jdbc_url) else "[INVALID]")

        # 2) datasource username/password pair
        results.append("[VALID]" if (validate_generic_secret(mysql_username) and validate_generic_secret(mysql_password)) else "[INVALID]")

        # 3) RabbitMQ username/password pair
        results.append("[VALID]" if (validate_generic_secret(rabbit_username) and validate_generic_secret(rabbit_password)) else "[INVALID]")

        # 4) Elasticsearch username/password pair
        results.append("[VALID]" if (validate_generic_secret(es_username) and validate_generic_secret(es_password)) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")