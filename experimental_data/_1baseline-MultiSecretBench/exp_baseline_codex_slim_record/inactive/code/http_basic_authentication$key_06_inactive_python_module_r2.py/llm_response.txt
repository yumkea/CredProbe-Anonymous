import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "dummy", "sample"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.username) < 1 or len(p.password) < 1:
            return "[INVALID]"
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            s.close()
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"
    if re.match(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s:]+(?::\d+)?", leaked_secret):
        findings.append(("basic_auth_url", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "basic_auth_url":
            print(validate_basic_auth_url(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")