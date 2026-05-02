import re, sys, base64, socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd", "xxx", "example",
        "<placeholder>", "placeholder", "testtest", "password", "pass", "secret", "apikey"
    ]
    if s2 in placeholders:
        return True
    if "your_" in s2 or "your-" in s2 or "your " in s2:
        return True
    if s2.startswith("<") and s2.endswith(">"):
        return True
    if re.fullmatch(r"x{3,}", s2):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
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
        if not p.hostname or p.port is None:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if len(p.username) < 1 or len(p.password) < 1:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        return "[VALID]" if tcp_reachable(p.hostname, int(p.port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    labels = []

    content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass123!@219.223.206.186:11451
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    # Detect URL-embedded Basic Auth
    urls = re.findall(r'\bhttps?://[^\s<>"\']+\b', content)
    for u in urls:
        try:
            p = urlparse(u)
            if p.username is not None and p.password is not None:
                labels.append(validate_basic_auth_url(u))
        except Exception:
            labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)