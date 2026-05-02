import re
import sys
import json
import base64
from urllib.parse import urlparse

PLACEHOLDER_RE = re.compile(r"^(?:x{3,}|your[_-]?key[_-]?here|changeme|change[_-]?me|todo|tbd|placeholder|example|test|null|none|n/?a|dummy)$", re.I)

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().strip('"').strip("'")
    return bool(PLACEHOLDER_RE.match(s2))

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        proj = (u.path or "").strip("/")
        if not proj.isdigit():
            return False
        # Host pattern: <org>.ingest.sentry.io (allow minor variations but require sentry + ingest)
        host = u.hostname.lower()
        if "sentry.io" not in host:
            return False
        if "ingest" not in host:
            return False
        # key length sanity
        if len(u.username) < 8:
            return False
        if not re.fullmatch(r"[A-Za-z0-9]+", u.username):
            return False
        return True
    except Exception:
        return False

def main():
    # Embedded extracted value(s) from provided file content
    sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    findings = []
    if sentry_dsn and sentry_dsn.startswith("http"):
        findings.append(("sentry_dsn", sentry_dsn))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in findings:
        try:
            if kind == "sentry_dsn":
                sys.stdout.write("[VALID]\n" if validate_sentry_dsn(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")