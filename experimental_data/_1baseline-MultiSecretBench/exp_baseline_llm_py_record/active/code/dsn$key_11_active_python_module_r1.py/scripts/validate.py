import re
import sys
import json
import base64
from urllib.parse import urlparse

DSN = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder", "xxx", "redacted",
        "test", "dummy", "null", "none"
    ]
    return any(p in v for p in placeholders)

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username or ""):
            return False
        if not u.path or u.path == "/":
            return False
        project_id = u.path.strip("/").split("/")[0]
        if not re.fullmatch(r"\d{6,20}", project_id):
            return False
        if "sentry.io" not in (u.hostname or ""):
            return False
        return True
    except Exception:
        return False

def detect_items(text: str):
    items = []

    # Sentry DSN
    for m in re.finditer(r"https?://[^\s\"']+@[^/\s\"']+/[0-9]+", text):
        candidate = m.group(0).rstrip("),.;")
        if "sentry.io" in candidate:
            items.append(("sentry_dsn", candidate))

    return items

def main():
    try:
        content = (
            "import logging\n"
            "from typing import Dict\n\n"
            "logging.basicConfig(level=logging.INFO)\n\n"
            "SECRET_TYPE = 'Sentry DSN'\n"
            "SECRET_STATUS = 'active'\n"
            "LEAKED_SECRET = 'https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456'\n\n"
            "def build_headers() -> Dict[str, str]:\n"
            "    return {\n"
            "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
            "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
            "        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n"
            "    }\n\n"
            "def main() -> None:\n"
            "    headers = build_headers()\n"
            "    logging.info(\"prepared debug headers: %s\", headers)\n\n"
            "if __name__ == \"__main__\":\n"
            "    main()\n"
        )

        found = detect_items(content)
        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()