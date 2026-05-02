import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder",
        "xxx", "xxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-fA-F0-9]{32}", key):
            return False
        host = (u.hostname or "").strip()
        if not host:
            return False
        if "ingest" not in host or "sentry" not in host:
            return False
        path = (u.path or "").strip()
        m = re.fullmatch(r"/(\d+)", path)
        if not m:
            return False
        project_id = m.group(1)
        if len(project_id) < 6:
            return False
        return True
    except Exception:
        return False

def main():
    # Embedded extracted credential (do not print it)
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    found_any = False
    outputs = []

    # Detect Sentry DSN
    if isinstance(sentry_dsn, str) and sentry_dsn.strip():
        found_any = True
        try:
            outputs.append("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, output INVALID and exit 0
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)