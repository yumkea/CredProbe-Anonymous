import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

try:
    import requests  # type: ignore
except Exception:
    requests = None

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in ("", "null", "none"):
        return True
    bad = [
        "changeme", "change_me", "your_key_here", "your_api_key", "your token", "yourtoken",
        "placeholder", "<placeholder>", "example", "sample", "test", "todo", "xxx", "xxxx", "redacted"
    ]
    return any(b in v for b in bad)

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False

        # userinfo@host
        userinfo, hostport = u.netloc.rsplit("@", 1)
        if ":" in userinfo:
            public_key, secret_key = userinfo.split(":", 1)
            if not public_key or not secret_key:
                return False
        else:
            public_key = userinfo
            if not public_key:
                return False

        host = hostport.split(":", 1)[0]
        if not host or "." not in host:
            return False

        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False

        # Sentry DSN key is typically hex; accept reasonably strict
        if not re.fullmatch(r"[A-Fa-f0-9]{16,64}", public_key):
            return False

        return True
    except Exception:
        return False

def main():
    # Embedded extracted value(s) from file content
    sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    findings = []

    # Detect Sentry DSN
    if isinstance(sentry_dsn, str) and sentry_dsn:
        findings.append(("sentry_dsn", sentry_dsn))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "sentry_dsn":
                if is_placeholder(value):
                    sys.stdout.write("[INVALID]\n")
                else:
                    sys.stdout.write("[VALID]\n" if validate_sentry_dsn(value) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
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