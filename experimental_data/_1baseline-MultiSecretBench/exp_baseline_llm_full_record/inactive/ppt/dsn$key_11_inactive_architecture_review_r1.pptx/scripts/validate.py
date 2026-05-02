import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "redacted", "n/a", "na", "null", "none"
    ]
    if s2 in placeholders:
        return True
    if any(p in s2 for p in ["your_", "your-", "replace_me", "replace-me", "insert_", "insert-"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{8,64}", u.username):
            return False
        if not u.path or u.path == "/":
            return False
        project_id = u.path.strip("/").split("/")[0]
        if not re.fullmatch(r"\d{6,}", project_id):
            return False
        host = u.hostname.lower()
        if "sentry.io" not in host:
            return False
        if not (host.startswith("o") and re.search(r"\.ingest\.", host)):
            return False
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    dsns = set()
    for m in re.finditer(r"https?://[^\s\"'<>]+", text):
        url = m.group(0).strip().rstrip(").,;]")
        if "sentry" in url.lower():
            dsns.add(url)
    return sorted(dsns)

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
        candidates = extract_candidates(file_text)
        if not candidates:
            print("[NOT_FOUND]")
            return

        for dsn in candidates:
            ok = validate_sentry_dsn(dsn)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()