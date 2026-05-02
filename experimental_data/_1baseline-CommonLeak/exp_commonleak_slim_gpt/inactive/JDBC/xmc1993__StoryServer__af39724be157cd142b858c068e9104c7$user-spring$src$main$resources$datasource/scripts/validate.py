import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key_here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxx", "xxxx",
        "password", "pass", "secret", "token", "key", "root"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or port <= 0 or port > 65535:
            return False
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url or not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)
        host = parsed.hostname
        port = parsed.port or 3306
        if not host:
            return "[INVALID]"
        return "[VALID]" if tcp_reachable(host, port, timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(name: str, value: str) -> str:
    try:
        if value is None:
            return "[INVALID]"
        v = value.strip()
        if len(v) < 1:
            return "[INVALID]"
        if is_placeholder(v):
            return "[INVALID]"
        if len(v) >= 8:
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []

        # Extracted from provided file content
        jdbc_url = "jdbc:mysql://47.93.242.215:3306/story?useUnicode=true&characterEncoding=utf8"
        jdbc_username = "root"
        jdbc_password = "xmc117014"

        # Validate DB connection string (TCP reachability)
        findings.append(validate_mysql_jdbc_url(jdbc_url))

        # Validate credentials as generic secrets (format/non-placeholder)
        findings.append(validate_generic_secret("jdbc.username", jdbc_username))
        findings.append(validate_generic_secret("jdbc.password", jdbc_password))

        if not findings:
            safe_print("[NOT_FOUND]")
        else:
            for r in findings:
                safe_print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID for any unexpected issue
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()