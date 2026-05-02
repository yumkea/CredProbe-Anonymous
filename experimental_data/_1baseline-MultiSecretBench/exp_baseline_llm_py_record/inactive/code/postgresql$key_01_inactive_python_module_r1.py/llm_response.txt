import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(conn: str) -> str:
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not u.hostname:
            return "[INVALID]"
        port = u.port or 5432
        if port < 1 or port > 65535:
            return "[INVALID]"
        if not u.username or u.password is None:
            return "[INVALID]"
        if not u.path or u.path == "/":
            return "[INVALID]"

        # Live validation (connectivity only; avoids DB driver dependencies and write actions)
        if tcp_check(u.hostname, port, timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    labels = []

    if re.search(r"\bpostgres(?:ql)?://", LEAKED_SECRET):
        labels.append(validate_postgres_conn_str(LEAKED_SECRET))

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on any unexpected error
        print("[INVALID]")