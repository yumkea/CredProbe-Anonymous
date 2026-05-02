import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "example", "<placeholder>", "placeholder", "test", "dummy"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
            return False
        if not u.path:
            return False
        m = re.fullmatch(r"/(\d+)", u.path)
        if not m:
            return False
        project_id = m.group(1)
        if len(project_id) < 6:
            return False
        host = u.hostname.lower()
        if "sentry.io" not in host:
            return False
        if not (".ingest." in host or host.startswith("o") or ".ingest" in host):
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    if sentry_dsn:
        found_any = True
        try:
            outputs.append("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)