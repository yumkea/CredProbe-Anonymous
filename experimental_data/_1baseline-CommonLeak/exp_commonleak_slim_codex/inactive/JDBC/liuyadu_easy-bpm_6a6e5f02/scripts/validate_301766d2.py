import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "password", "passwd", "root", "admin", "null", "none", ""
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc(jdbc_url, user=None, password=None, timeout=5):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        p = urlparse(core)
        host = p.hostname
        port = p.port or 3306
        qs = parse_qs(p.query)
        q_user = qs.get("user", [None])[0]
        q_pass = qs.get("password", [None])[0]
        eff_user = user if user else q_user
        eff_pass = password if password else q_pass

        if not host or not eff_user or eff_pass is None:
            return False

        if is_placeholder(eff_user) or is_placeholder(eff_pass):
            return False

        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        if value is None:
            return False
        v = value.strip()
        if len(v) < 1:
            return False
        if is_placeholder(v):
            return False
        return len(v) >= 8
    except Exception:
        return False

if __name__ == "__main__":
    findings = []

    db_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    user = "root"
    password = "123456"

    findings.append(validate_mysql_jdbc(db_url, user, password))
    findings.append(validate_generic_secret(password))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")