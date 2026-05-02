import re, sys, base64, socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme","change_me","password","pass","passwd","pwd","secret","token","key",
    "your_key_here","your-api-key","your_api_key","yourpassword","example","test",
    "todo","tbd","xxx","<placeholder>","placeholder","sample","demo"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    v2 = re.sub(r'[\s"\']+', "", v)
    if v2 in PLACEHOLDERS:
        return True
    if "your" in v2 and ("key" in v2 or "token" in v2 or "password" in v2 or "secret" in v2):
        return True
    if set(v2) <= {"x", "*"} and len(v2) >= 3:
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(u: str) -> str:
    try:
        p = urlparse(u.strip())
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.port is None:
            return "[INVALID]"
        username = p.username
        password = p.password
        if username is None or password is None:
            return "[INVALID]"
        if len(username) < 1 or len(password) < 1:
            return "[INVALID]"
        if is_placeholder(username) or is_placeholder(password):
            return "[INVALID]"
        # Validate that user:pass can be encoded to Basic auth header (format check)
        token = base64.b64encode((username + ":" + password).encode("utf-8")).decode("ascii")
        if not token or not re.fullmatch(r"[A-Za-z0-9+/=]+", token):
            return "[INVALID]"
        # Live-ish validation: ensure target host:port reachable via TCP
        return "[VALID]" if tcp_reachable(p.hostname, p.port, timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_items(text: str):
    items = []

    # URL-embedded basic auth: scheme://user:pass@host:port
    for m in re.finditer(r'\bhttps?://[^\s/@:]+:[^\s/@]+@[A-Za-z0-9\.\-]+:\d{2,5}\b', text):
        items.append(("basic_auth_url", m.group(0)))

    return items

def main():
    try:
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
        found = detect_items(content)
        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            if kind == "basic_auth_url":
                sys.stdout.write(validate_basic_auth_url(value) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; output INVALID for safety
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()