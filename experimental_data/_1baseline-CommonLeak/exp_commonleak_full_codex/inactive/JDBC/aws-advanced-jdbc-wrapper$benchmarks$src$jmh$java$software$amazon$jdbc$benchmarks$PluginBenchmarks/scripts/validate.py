import re
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.username or not p.password or not p.hostname or not p.path or p.path == "/":
            return "[INVALID]"
        if p.port is None:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = r'''private static final String CONNECTION_STRING = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb";'''
        found = []

        m = re.findall(r'postgres(?:ql)?://[^\s"\'<>]+', content, flags=re.IGNORECASE)
        for uri in m:
            found.append(validate_postgres_conn(uri))

        if not found:
            print("[NOT_FOUND]")
        else:
            for r in found:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()