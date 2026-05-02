import re
import sys
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
    except Exception:
        return False
    if u.scheme not in ("http", "https"):
        return False
    if not u.username:
        return False
    if not re.fullmatch(r"[a-fA-F0-9]{32,64}", u.username):
        return False
    host = u.hostname or ""
    if "sentry" not in host:
        return False
    path = (u.path or "").strip("/")
    if not path or not re.fullmatch(r"\d{6,20}", path):
        return False
    if u.password is not None and u.password != "":
        return False
    if u.query or u.fragment:
        return False
    return True

def main():
    outputs = []
    try:
        dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        outputs.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
        return
    sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")