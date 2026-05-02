import re
import socket
from urllib.parse import urlparse, parse_qs

def print_label(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(v):
    if v is None:
        return True
    s = str(v).strip().lower()
    placeholders = {
        "", "xxx", "xxxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", '""', "''"
    }
    return s in placeholders

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        p = urlparse(core)
        if p.scheme != "mysql":
            return False
        if not p.hostname or not p.path:
            return False
        port = p.port if p.port else 3306
        qs = parse_qs(p.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not user or not password:
            return False
        sock = socket.create_connection((p.hostname, port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        if is_placeholder(value):
            return False
        s = str(value).strip()
        return len(s) >= 6
    except Exception:
        return False

def validate_address(host, port):
    try:
        socket.create_connection((host, int(port)), timeout=5).close()
        return True
    except Exception:
        return False

def main():
    findings = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    findings.append(validate_mysql_jdbc_url(jdbc_url))

    findings.append(validate_generic_secret("123456"))  # spring.datasource.master.password
    findings.append(validate_generic_secret("guest"))   # rabbitmq password
    findings.append(validate_generic_secret("123456"))  # es password

    findings.append(validate_address("127.0.0.1", 6379))  # redis host/port
    findings.append(validate_address("127.0.0.1", 5672))  # rabbitmq host/port
    findings.append(validate_address("127.0.0.1", 9200))  # es host/port

    findings.append(validate_generic_secret("xxxxx"))  # notify-url placeholder
    findings.append(validate_generic_secret("xxxxx"))  # alipay notify-url placeholder

    if not findings:
        print_label("[NOT_FOUND]")
        return

    for ok in findings:
        print_label("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print_label("[INVALID]")