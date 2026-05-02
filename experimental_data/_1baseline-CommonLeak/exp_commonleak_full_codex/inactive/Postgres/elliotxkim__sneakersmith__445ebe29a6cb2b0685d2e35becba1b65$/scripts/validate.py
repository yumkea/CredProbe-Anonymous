import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "undefined", "replace_me"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_postgres_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port or 5432
        sock = socket.create_connection((p.hostname, port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if not value or not value.strip():
        return False
    if is_placeholder(value):
        return False
    return len(value.strip()) >= 8

if __name__ == "__main__":
    try:
        findings = []

        sql_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/ydumjrcw"
        cloud_name = "paulsg10"
        api_key = "721966153875552"
        api_secret = "oaH3O93G_GGRneNJcp2c975OTiI"

        if re.search(r"^postgres(?:ql)?://", sql_url):
            findings.append(("postgres", sql_url))

        if re.fullmatch(r"\d{12,20}", api_key):
            findings.append(("generic_secret", api_key))

        if validate_generic_secret(api_secret):
            findings.append(("generic_secret", api_secret))

        # CLOUD_NAME alone is not treated as secret/PII to avoid false positives.

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, val in findings:
                if ftype == "postgres":
                    print("[VALID]" if validate_postgres_url(val) else "[INVALID]")
                elif ftype == "generic_secret":
                    print("[VALID]" if validate_generic_secret(val) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")