import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not isinstance(dsn, str) or is_placeholder(dsn):
        return False
    if len(dsn) < 20 or len(dsn) > 300:
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if u.password:
            return False

        # Sentry public key is typically 32 hex, but allow 16-64 hex to be safe.
        if not re.fullmatch(r"[a-f0-9]{16,64}", u.username, re.IGNORECASE):
            return False

        # Path ends with /<project_id>
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{3,20}", path):
            return False

        # Host should contain "sentry" (or known sentry ingest host patterns)
        host = u.hostname.lower()
        if "sentry" not in host:
            # allow common "ingest." subdomains where "sentry" still appears
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    # Detect Sentry DSN-like strings
    # Be conservative: require scheme://<hex>@<host>/<digits>
    if re.search(r"https?://[a-f0-9]{16,64}@[^/\s]+/\d{3,20}", leaked_secret, re.IGNORECASE):
        findings.append(("sentry_dsn", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "sentry_dsn":
                sys.stdout.write("[VALID]\n" if validate_sentry_dsn(value) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for unexpected failure
        sys.stdout.write("[INVALID]\n")