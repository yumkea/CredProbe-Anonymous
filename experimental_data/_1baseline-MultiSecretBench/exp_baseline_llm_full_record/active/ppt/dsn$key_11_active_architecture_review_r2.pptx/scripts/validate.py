import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if "your " in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not (u.username and re.fullmatch(r"[0-9a-fA-F]{32}", u.username)):
            return False
        if not re.search(r"\bingest\b", u.hostname):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        # org id is usually in subdomain like o123..., but accept variants as long as host is sentry ingest domain
        if "sentry.io" not in u.hostname:
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Embedded value extracted from provided file content
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    if sentry_dsn and sentry_dsn.strip():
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
        # Must not raise; print INVALID if anything unexpected happens
        sys.stdout.write("[INVALID]\n")