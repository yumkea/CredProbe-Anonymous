import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "yourpassword", "your_password", "yourpass", "your_pass",
        "yourusername", "your_username", "youruser", "your_user",
        "your_api_key", "your_api_key_here", "api_key_here",
        "your_key", "your_key_here", "xxx", "xxxxx", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "test", "demo"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "placeholder" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not (1 <= int(port) <= 65535):
            return False
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.port is None:
            return "[INVALID]"
        user = p.username
        pw = p.password
        if not user or pw is None or pw == "":
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pw):
            return "[INVALID]"
        if len(user) < 1 or len(pw) < 6:
            return "[INVALID]"
        # Live validation: only connectivity to host:port as per constraints
        ok = tcp_check(p.hostname, p.port, timeout=5.0)
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    # Extracted embedded credential from provided file content (hardcoded, no I/O)
    basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"
    findings.append(("basic_auth_url", basic_auth_url))

    outputs = []
    for _, val in findings:
        outputs.append(validate_basic_auth_url(val))

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                line = "[INVALID]"
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")