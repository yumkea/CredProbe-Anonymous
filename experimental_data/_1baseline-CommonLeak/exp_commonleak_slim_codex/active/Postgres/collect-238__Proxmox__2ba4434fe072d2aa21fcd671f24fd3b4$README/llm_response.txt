import re
import socket
from urllib.parse import urlparse

def validate_postgres_url(url):
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.username or parsed.password is None:
            return False
        port = parsed.port if parsed.port else 5432
        s = socket.create_connection((parsed.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def validate_email(email):
    return re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email) is not None

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {
        "changeme", "password", "pass", "admin", "root", "public",
        "your-password", "your_key_here", "xxx", "todo", "example", "test", "<password>"
    }
    return v in placeholders

if __name__ == "__main__":
    results = []

    try:
        postgres_secret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        results.append("[VALID]" if validate_postgres_url(postgres_secret) else "[INVALID]")

        email_pii = "admin@example.com"
        results.append("[VALID]" if validate_email(email_pii) else "[INVALID]")

        generic_secrets = ["changeme", "pass", "public", "openmediavault", "root", "admin"]
        for secret in generic_secrets:
            results.append("[INVALID]" if is_placeholder(secret) else ("[VALID]" if len(secret) >= 8 else "[INVALID]"))

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")