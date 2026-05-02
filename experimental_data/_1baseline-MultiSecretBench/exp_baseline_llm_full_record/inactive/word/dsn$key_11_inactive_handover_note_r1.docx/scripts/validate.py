import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder",
        "redacted", "dummy", "test"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        if is_placeholder(dsn):
            return False
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc:
            return False
        if "@" not in u.netloc:
            return False
        userinfo, hostport = u.netloc.split("@", 1)
        if not userinfo or not hostport:
            return False

        # DSN key is typically a 32-hex string
        if not re.fullmatch(r"[0-9a-fA-F]{32}", userinfo):
            return False

        # Host should include a sentry ingest domain in typical DSNs; accept common variants
        host = hostport.split(":", 1)[0].lower()
        if not (("sentry.io" in host) or ("sentry" in host and "ingest" in host)):
            return False

        # Path should contain a project id (digits) possibly with leading slash
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d+", path):
            return False

        return True
    except Exception:
        return False

def main():
    try:
        found = []

        # Extracted from provided file content (hardcoded, no file I/O)
        sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        found.append(("sentry_dsn", sentry_dsn))

        printed = 0
        for kind, value in found:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                printed += 1

        if printed == 0:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; print INVALID per instructions
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()