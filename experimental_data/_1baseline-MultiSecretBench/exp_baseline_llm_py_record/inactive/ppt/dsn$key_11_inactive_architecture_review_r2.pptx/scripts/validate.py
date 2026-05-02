import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key", "your-token",
        "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc:
            return False
        if "@" not in u.netloc:
            return False
        userinfo, hostport = u.netloc.split("@", 1)
        if not userinfo:
            return False
        if ":" in userinfo:
            public_key, secret_key = userinfo.split(":", 1)
            if not public_key or not secret_key:
                return False
            key = public_key
        else:
            key = userinfo

        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", key):
            return False

        host = hostport.split(":", 1)[0].lower()
        if not host:
            return False
        if "sentry" not in host:
            return False

        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False

        return True
    except Exception:
        return False

def extract_candidates(text: str):
    dsns = set()
    for m in re.finditer(r"https?://[^\s\"'<>]+", text):
        url = m.group(0).strip().rstrip(").,;]")
        if "sentry" in url.lower() and "@" in url:
            dsns.add(url)
    return {"sentry_dsn": sorted(dsns)}

def main():
    try:
        file_text = """Architecture Review
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = extract_candidates(file_text)
        outputs = []

        for dsn in found.get("sentry_dsn", []):
            outputs.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)