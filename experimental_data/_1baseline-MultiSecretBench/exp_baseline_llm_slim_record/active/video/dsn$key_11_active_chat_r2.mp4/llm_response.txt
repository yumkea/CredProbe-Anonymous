import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip()
        u = urlparse(dsn)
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
        if not re.fullmatch(r"o\d+\.ingest\.[a-z0-9-]+\.sentry\.io", host):
            return False
        path = (u.path or "").strip()
        m = re.fullmatch(r"/(\d+)", path)
        if not m:
            return False
        project_id = m.group(1)
        if len(project_id) < 6:
            return False
        if u.password or u.query or u.fragment:
            return False
        return True
    except Exception:
        return False

def main():
    # Hardcoded extracted values from provided file content (no file I/O)
    candidates = [
        "https://2f0d5790008a48d545ecdd4f74fb197b@e4",
        "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
    ]

    found_any = False
    for dsn in candidates:
        found_any = True
        try:
            print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; must not print [ERROR]
        print("[INVALID]")