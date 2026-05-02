import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "yoursendgridusername", "yoursendgridpassword"
    }
    return s in placeholders or "your" in s and ("password" in s or "username" in s)

def validate_postgres_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port or 5432
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if not value or len(value.strip()) < 8:
        return False
    if is_placeholder(value):
        return False
    return True

if __name__ == "__main__":
    results = []

    # Extracted from provided content
    postgres_example = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb/foobar"
    secret_key_example = "SuperRandomLongStringToPreventDecryptionWithNumbers123456789"
    mail_user_example = "yourSendgridUsername"
    mail_pass_example = "yourSendgridPassword"

    # Database credential validation (live connectivity check per constraints)
    results.append("[VALID]" if validate_postgres_url(postgres_example) else "[INVALID]")

    # Generic secret validations
    results.append("[VALID]" if validate_generic_secret(secret_key_example) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(mail_user_example) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(mail_pass_example) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)