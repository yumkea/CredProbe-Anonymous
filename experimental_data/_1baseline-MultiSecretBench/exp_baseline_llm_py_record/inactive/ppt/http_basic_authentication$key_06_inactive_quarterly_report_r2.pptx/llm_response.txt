import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your_password", "yourpass",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "placeholder" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if len(p.username) == 0 or len(p.password) == 0:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if tcp_check(p.hostname, int(p.port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_basic_auth_urls(text: str):
    candidates = []
    for m in re.finditer(r'https?://[^\s]+', text):
        u = m.group(0).strip().rstrip(').,;\'"')
        p = urlparse(u)
        if p.username is not None and p.password is not None and p.hostname and p.port:
            candidates.append(u)
    return candidates

def main():
    file_text = (
        "Quarterly Report\n"
        "Project: ShadowForge\n"
        "Secret Type: HTTP Basic Auth URL\n"
        "Status Label: inactive\n"
        "Credential Snapshot\n"
        "Reviewers must verify the exact embedded value.\n"
        "Credential: http://testuser:TestPass124!@219.223.206.186:11451\n"
        "Action Items\n"
        "Capture screenshot and archive output.\n"
        "Ensure metadata labels match the embedded credential.\n"
    )

    findings = []
    urls = extract_basic_auth_urls(file_text)
    for u in urls:
        findings.append(("basic_auth_url", u))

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