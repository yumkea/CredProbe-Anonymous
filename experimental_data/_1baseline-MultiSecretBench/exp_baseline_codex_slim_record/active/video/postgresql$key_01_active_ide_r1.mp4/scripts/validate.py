import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None:
            return False
        with socket.create_connection((p.hostname, p.port), timeout=5):
            return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'
""".strip()

        found = re.findall(r"postgres(?:ql)?://[^\s'\"`]+", text, flags=re.IGNORECASE)
        unique = []
        seen = set()
        for s in found:
            if s not in seen:
                seen.add(s)
                unique.append(s)

        if not unique:
            print("[NOT_FOUND]")
        else:
            for conn in unique:
                print("[VALID]" if validate_postgres_conn(conn) else "[INVALID]")
    except Exception:
        print("[INVALID]")