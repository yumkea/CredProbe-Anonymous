import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your token", "your_token", "todo", "tbd", "placeholder", "<placeholder>",
        "example", "sample", "test", "xxx", "redacted", "dummy", "none", "null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*\-_\s]{4,}", v or ""):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False
        userinfo, hostport = u.netloc.split("@", 1)
        if not hostport:
            return False
        if ":" in userinfo:
            public_key = userinfo.split(":", 1)[0]
        else:
            public_key = userinfo
        if not re.fullmatch(r"[A-Fa-f0-9]{16,64}", public_key or ""):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{3,20}", path or ""):
            return False
        host = hostport.split(":", 1)[0].strip()
        if not host or "." not in host:
            return False
        if re.search(r"\s", dsn):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    content = """Quarterly Report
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

    dsns = set(re.findall(r"https?://[^\s\"'<>]+@[^/\s\"'<>]+/\d+", content))
    for dsn in sorted(dsns):
        findings.append(("sentry_dsn", dsn))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
            else:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)