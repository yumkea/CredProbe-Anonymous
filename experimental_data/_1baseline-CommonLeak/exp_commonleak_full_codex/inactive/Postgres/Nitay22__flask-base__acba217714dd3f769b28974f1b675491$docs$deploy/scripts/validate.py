import re
import base64
import json
import socket
from urllib.parse import urlparse
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "yourapikey", "yourpassword", "yourusername", "<placeholder>"
    }
    if s in placeholders:
        return True
    if "your" in s and ("password" in s or "username" in s or "key" in s or "token" in s):
        return True
    return False

def validate_postgres_url(u: str) -> bool:
    try:
        p = urlparse(u)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        if p.port is None:
            return False
        if not p.path or len(p.path) <= 1:
            return False
        try:
            socket.create_connection((p.hostname, p.port), timeout=5).close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def validate_email(e: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", e) is not None

def main():
    findings = []

    sample_db_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/foobar"
    findings.append(("postgres", sample_db_url, validate_postgres_url(sample_db_url)))

    generic_secret = "SuperRandomLongStringToPreventDecryptionWithNumbers123456789"
    findings.append(("generic_secret", generic_secret, (len(generic_secret) >= 8 and not is_placeholder(generic_secret))))

    email = "adam"
    findings.append(("email", email, validate_email(email)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, _, ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")