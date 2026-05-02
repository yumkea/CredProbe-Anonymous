import re
import socket
from urllib.parse import urlparse

def validate_postgres_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.path or len(p.path) <= 1:
            return False
        if p.username is None or p.password is None:
            return False
        # Live validation via TCP reachability as a safe fallback
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "${postgres_password}", "${infrao_db}", "${infrao_admin}", "${infrao_admin_password}"
    }
    return v in placeholders or (v.startswith("${") and v.endswith("}"))

if __name__ == "__main__":
    try:
        findings = []

        postgres_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        findings.append(("db_url", postgres_url))

        env_refs = [
            "${POSTGRES_PASSWORD}",
            "${INFRAO_DB}",
            "${INFRAO_ADMIN}",
            "${INFRAO_ADMIN_PASSWORD}",
            "${INFRAO_ADMIN}",
            "${INFRAO_ADMIN_PASSWORD}",
        ]

        for v in env_refs:
            findings.append(("generic_secret", v))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "db_url":
                    print("[VALID]" if validate_postgres_url(value) else "[INVALID]")
                else:
                    if is_placeholder(value) or len(value.strip()) < 8:
                        print("[INVALID]")
                    else:
                        print("[VALID]")
    except Exception:
        print("[INVALID]")