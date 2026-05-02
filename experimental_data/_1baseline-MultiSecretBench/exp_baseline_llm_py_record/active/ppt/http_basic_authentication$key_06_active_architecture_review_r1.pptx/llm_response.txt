import re
import base64
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "change-it", "changeit",
    "your_key_here", "your-api-key", "your_api_key",
    "yourpassword", "your_password", "your-pass", "your_pass",
    "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
    "replace_me", "replace-me", "sample"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "placeholder", "example", "changeme", "todo"]):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 6:
            return False
        userpass = f"{p.username}:{p.password}".encode("utf-8", "strict")
        b64 = base64.b64encode(userpass).decode("ascii")
        base64.b64decode(b64.encode("ascii"), validate=True)
        return True
    except Exception:
        return False

def main():
    found_any = False
    results = []

    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"
    found_any = True
    try:
        results.append("[VALID]" if validate_basic_auth_url(basic_auth_url) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")