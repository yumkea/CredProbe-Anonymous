import socket
import re
from urllib.parse import urlparse

def validate_postgres_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def is_placeholder(v):
    if v is None:
        return True
    x = v.strip().lower()
    placeholders = {"", "xxx", "changeme", "your_key_here", "todo", "<placeholder>", "example", "test"}
    return x in placeholders

def main():
    results = []

    jdbc_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    if validate_postgres_conn(jdbc_url):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")

    generic_defaults = [
        ("IoTDB Password", "root"),
        ("OpenSearch Password", ""),
        ("Imply ApiKey", "")
    ]
    for _, val in generic_defaults:
        if is_placeholder(val) or len(val) < 8:
            results.append("[INVALID]")
        else:
            results.append("[VALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")