import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "replace_me", "none", "null"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        if is_placeholder(dsn):
            return False
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Sentry DSN'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""
        findings = []

        dsn_pattern = re.compile(r"https?://[A-Za-z0-9]+@[^/\s]+/\d+")
        for m in dsn_pattern.finditer(text):
            findings.append(("sentry_dsn", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()