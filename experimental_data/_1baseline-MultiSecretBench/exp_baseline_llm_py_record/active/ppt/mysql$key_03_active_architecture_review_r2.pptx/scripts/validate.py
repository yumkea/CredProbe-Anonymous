import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> str:
    try:
        m = re.match(r"^\s*jdbc:(mysql://.+)\s*$", jdbc_url)
        if not m:
            return "[INVALID]"
        url = m.group(1)
        p = urlparse(url)
        if p.scheme != "mysql":
            return "[INVALID]"
        host = p.hostname
        port = p.port or 3306
        if not host:
            return "[INVALID]"
        qs = parse_qs(p.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not user or not password:
            return "[INVALID]"

        placeholder_re = re.compile(r"^(x+|xxx+|changeme|change_me|your(_|-)?(password|pass|pwd|secret|token|key)|todo|example|test|placeholder|null|none|password)$", re.I)
        if placeholder_re.match(password.strip()) or len(password.strip()) < 8:
            return "[INVALID]"

        try:
            with socket.create_connection((host, port), timeout=timeout):
                return "[VALID]"
        except OSError:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = 0
    outputs = []

    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    found += 1
    outputs.append(validate_mysql_jdbc_url(mysql_jdbc))

    if found == 0:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")