import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "yourpassword", "yourusername", "your_api_key",
        "yoursendgridusername", "yoursendgridpassword"
    }
    if s in placeholders:
        return True
    if "your" in s and ("password" in s or "username" in s or "key" in s):
        return True
    return False

def validate_postgres_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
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

def validate_generic_secret(v: str) -> bool:
    if not v or len(v.strip()) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def main():
    results = []

    # Extracted from provided content
    db_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/foobar"
    secret_key = "SuperRandomLongStringToPreventDecryptionWithNumbers123456789"
    mail_user = "yourSendgridUsername"
    mail_pass = "yourSendgridPassword"

    # Database credential validation (live TCP reachability per allowed fallback)
    results.append("[VALID]" if validate_postgres_conn(db_url) else "[INVALID]")

    # Generic secret validations
    results.append("[VALID]" if validate_generic_secret(secret_key) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(mail_user) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(mail_pass) else "[INVALID]")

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