import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtokenhere", "your_token_here", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "placeholder", "example", "test", "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v:
            return True
    return False


def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or not u.path:
            return False
        if u.username is None or u.username.strip() == "":
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-f0-9]{32}", key):
            return False
        proj = u.path.strip("/").split("/")[0] if u.path else ""
        if not re.fullmatch(r"\d{6,20}", proj):
            return False
        host = u.hostname or ""
        if "ingest" not in host:
            return False
        org_part = host.split(".")[0]
        if not re.fullmatch(r"o\d{8,22}", org_part):
            return False
        return True
    except Exception:
        return False


def main():
    found = []

    # Embedded from file content (line break in source joined)
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    found.append(("sentry_dsn", sentry_dsn))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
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