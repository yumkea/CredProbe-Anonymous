import re
import sys
import json
import base64
from urllib.parse import urlparse

PLACEHOLDER_RE = re.compile(r"^(?:x+|your[_-]?(?:api)?[_-]?key[_-]?here|change(?:me)?|todo|<placeholder>|example|test|null|none|n/?a)$", re.I)

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = (val or "").strip()
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if re.search(r"(?:redacted|REDACTED)", v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    d = dsn.strip()
    # Basic Sentry DSN format: https://<public_key>@o<orgid>.ingest.<region>.sentry.io/<project_id>
    try:
        u = urlparse(d)
    except Exception:
        return False
    if u.scheme not in ("http", "https"):
        return False
    if not u.netloc or "@" not in u.netloc:
        return False

    userinfo, host = u.netloc.rsplit("@", 1)
    public_key = userinfo.strip()

    if not re.fullmatch(r"[a-fA-F0-9]{32}", public_key):
        return False

    # Host checks
    host_l = host.lower().strip()
    if not host_l:
        return False
    if ".sentry.io" not in host_l:
        return False
    if "ingest" not in host_l:
        return False
    if not re.search(r"^o\d+\.", host_l):
        return False

    # Path should end with /<digits>
    path = (u.path or "").strip()
    m = re.fullmatch(r"/(\d+)", path)
    if not m:
        return False
    project_id = m.group(1)
    if not project_id or len(project_id) < 4:
        return False

    return True

def main():
    found_any = False

    # Extracted from provided file content (line break occurred in source; normalized here)
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    # Validate Sentry DSN
    found_any = True
    try:
        if validate_sentry_dsn(sentry_dsn):
            safe_print("[VALID]")
        else:
            safe_print("[INVALID]")
    except Exception:
        safe_print("[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID rather than raising.
        safe_print("[INVALID]")