import re
import base64
import json
from urllib.parse import urlparse
import socket

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "todo", "changeme", "your_key_here", "yourapikey",
        "yourpassword", "example", "test", "sample", "<placeholder>",
        "yoursendgridusername", "yoursendgridpassword"
    }
    return s in placeholders or s.startswith("your") or "example" in s

def validate_generic_secret(value: str) -> str:
    if is_placeholder(value):
        return "[INVALID]"
    return "[VALID]" if len(value.strip()) >= 8 else "[INVALID]"

def validate_postgres_url(u: str) -> str:
    try:
        p = urlparse(u)
        if p.scheme not in ("postgres", "postgresql"):
            return "[INVALID]"
        if not p.hostname or not p.path or not p.username or p.password is None:
            return "[INVALID]"
        port_ok = p.port is not None and 1 <= int(p.port) <= 65535
        return "[VALID]" if port_ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_email(v: str) -> str:
    return "[VALID]" if re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", v or "") else "[INVALID]"

def validate_basic_auth_url(u: str) -> str:
    try:
        p = urlparse(u)
        if p.username and p.password and p.hostname:
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_phone(v: str) -> str:
    s = re.sub(r"[ \-\(\)]", "", v)
    if re.fullmatch(r"\+?\d{7,15}", s):
        return "[VALID]"
    return "[INVALID]"

def main():
    results = []

    # Extracted candidates from provided content
    secret_key = "SuperRandomLongStringToPreventDecryptionWithNumbers123456789"
    db_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/foobar"
    email_example = "adam"

    # Validate detected secrets/PII
    results.append(validate_generic_secret(secret_key))
    results.append(validate_postgres_url(db_url))

    # "Email: adam" is present but not valid email format; treat as detected potential email field content
    results.append(validate_email(email_example))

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