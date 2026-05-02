import re
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "dummy", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
    except Exception:
        return False

    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname:
        return False
    host = u.hostname.lower()

    # Typical forms:
    # https://<public_key>@o<org>.ingest.sentry.io/<project_id>
    # allow minor variations as long as host contains sentry.io and path has numeric project id
    if "sentry.io" not in host:
        return False

    if not u.username:
        return False
    pub = u.username.strip()
    if not re.fullmatch(r"[A-Fa-f0-9]{16,64}", pub):
        return False

    path = (u.path or "").strip("/")
    if not re.fullmatch(r"\d{6,20}", path):
        return False

    # org slug and ingest host pattern
    # Be lenient: accept o<digits>.<something>.sentry.io or similar
    if not re.search(r"\bo\d{6,20}\b", host):
        return False

    return True

def detect_secrets(text: str):
    found = []
    # Sentry DSN
    for m in re.finditer(r"https?://[^\s'\"<>]+@[^/\s'\"<>]+/\d{3,20}", text):
        found.append(("sentry_dsn", m.group(0)))
    return found

def main():
    file_text = """import logging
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
    results = []
    secrets = detect_secrets(file_text)
    if not secrets:
        print("[NOT_FOUND]")
        return

    for kind, val in secrets:
        try:
            if kind == "sentry_dsn":
                results.append("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
            else:
                results.append("[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")