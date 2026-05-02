import re
import sys
import socket
from urllib.parse import urlparse

def validate_postgres_conn_str(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        if u.username is None or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        port = u.port if u.port is not None else 5432
        if not (1 <= int(port) <= 65535):
            return False
        return True
    except Exception:
        return False

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Database Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
LOG_LEVEL=info
"""
        found = []

        m = re.search(r"LEAKED_SECRET_VALUE=(postgres(?:ql)?://[^\s]+)", content)
        if m:
            found.append(("postgres_conn", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "postgres_conn":
                if not validate_postgres_conn_str(val):
                    print("[INVALID]")
                    continue
                u = urlparse(val)
                host = u.hostname
                port = u.port if u.port is not None else 5432
                # Live check allowed: TCP reachability for DB category when DB driver use is optional.
                ok = tcp_check(host, port, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; mark as invalid for any unexpected error.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()