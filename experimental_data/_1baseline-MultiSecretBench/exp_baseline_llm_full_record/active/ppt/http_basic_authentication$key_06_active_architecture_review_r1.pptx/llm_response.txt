import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "your_api_key_here",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.username is None or p.password is None:
            return "[INVALID]"
        if p.port is None:
            return "[INVALID]"
        if not (1 <= int(p.port) <= 65535):
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        try:
            s = socket.create_connection((p.hostname, int(p.port)), timeout=5)
            try:
                s.close()
            except Exception:
                pass
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"
    if re.search(r"://[^/\s:@]+:[^/\s@]+@", basic_auth_url):
        findings.append(("basic_auth_url", basic_auth_url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "basic_auth_url":
                print(validate_basic_auth_url(value))
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass