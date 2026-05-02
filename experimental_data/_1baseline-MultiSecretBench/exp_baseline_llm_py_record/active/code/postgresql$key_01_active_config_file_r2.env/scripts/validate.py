import re
import socket
from urllib.parse import urlparse

def validate_postgres_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username:
            return False
        # lightweight reachability check to avoid requiring psycopg2 in runtime env
        with socket.create_connection((p.hostname, int(p.port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    outputs = []

    content = (
        'APP_NAME=shadowforge\n'
        'SECRET_TYPE="Database Connection String"\n'
        'SECRET_STATUS="active"\n'
        'LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"\n'
        'FEATURE_CAPTURE=true\n'
        'REQUEST_TIMEOUT=30\n'
    )

    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
    if m:
        leaked = m.group(1).strip()
        if leaked.startswith(("postgresql://", "postgres://")):
            outputs.append("[VALID]" if validate_postgres_uri(leaked) else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")