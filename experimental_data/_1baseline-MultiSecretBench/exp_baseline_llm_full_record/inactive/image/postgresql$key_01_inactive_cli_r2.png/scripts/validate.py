import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_url(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port:
            return False
        if not u.username or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def main():
    try:
        file_text = (
            "user@devbox:~/project$ cat config/runtime.env\n"
            "APP_ENV=staging\n"
            "REQUEST_TIMEOUT=30\n"
            "FEATURE_FLAG_NEW_REPORTING=true\n"
            "LEAKED_SECRET_TYPE=Database Connection String\n"
            "LEAKED_SECRET_STATUS=inactive\n"
            "LEAKED_SECRET_VALUE=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb\n"
            "LOG_LEVEL=info\n"
        )

        found = []

        m = re.search(r"LEAKED_SECRET_VALUE=(postgres(?:ql)?://[^\s]+)", file_text)
        if m:
            found.append(("postgres_url", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "postgres_url":
                ok = validate_postgres_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()