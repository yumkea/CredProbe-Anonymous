import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().lower()
    if not s2:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "your_token_here", "yourtoken", "todo", "tbd", "xxx", "example", "test", "sample",
        "<placeholder>", "{placeholder}", "placeholder"
    ]
    if s2 in placeholders:
        return True
    for p in placeholders:
        if p in s2 and len(s2) <= 64:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
            return False
        host = (u.hostname or "").strip()
        if not host:
            return False
        if ".ingest." not in host or not host.endswith(".sentry.io"):
            return False
        path = (u.path or "").strip()
        m = re.fullmatch(r"/(\d+)", path)
        if not m:
            return False
        project_id = m.group(1)
        if not project_id or int(project_id) <= 0:
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    leakedSecret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    found.append(("sentry_dsn", leakedSecret))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "sentry_dsn":
                ok = validate_sentry_dsn(val)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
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
        sys.exit(0)