import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "placeholder"
    }
    if low in placeholders:
        return True
    if "your_" in low or "replace" in low:
        return True
    return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    findings = []
    try:
        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"
        if re.match(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s:]+(?::\d+)?", leaked_secret):
            findings.append(validate_basic_auth_url(leaked_secret))
    except Exception:
        findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")