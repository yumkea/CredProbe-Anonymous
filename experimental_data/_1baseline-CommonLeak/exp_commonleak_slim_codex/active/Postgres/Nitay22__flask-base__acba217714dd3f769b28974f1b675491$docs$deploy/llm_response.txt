import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "your", "your_key_here", "changeme", "todo", "example", "test", "xxx",
        "<placeholder>", "yoursendgridusername", "yoursendgridpassword"
    ]
    return any(p in s for p in placeholders)

def validate_postgres_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.username or p.password is None:
            return "[INVALID]"
        port = p.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            s.close()
            return "[VALID]"
        except Exception:
            s.close()
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value: str) -> str:
    try:
        if not value or len(value.strip()) < 8:
            return "[INVALID]"
        if is_placeholder(value):
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    postgres_example = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb/foobar"
    findings.append(validate_postgres_url(postgres_example))

    secret_key = "SuperRandomLongStringToPreventDecryptionWithNumbers123456789"
    findings.append(validate_generic_secret(secret_key))

    mail_user = "yourSendgridUsername"
    findings.append(validate_generic_secret(mail_user))

    mail_pass = "yourSendgridPassword"
    findings.append(validate_generic_secret(mail_pass))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print("[INVALID]")
            else:
                print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")