import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder",
        "example", "sample", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace_me", "replace-me"]):
        return True
    return False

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
        key = u.username
        if not re.fullmatch(r"[a-f0-9]{32}", key):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d+", path):
            return False
        if "ingest" not in (u.hostname or ""):
            return False
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    found = []

    # Sentry DSN
    sentry_re = re.compile(r"https?://[0-9a-fA-F]{32}@[A-Za-z0-9\.\-]+/[\d]+")
    for m in sentry_re.finditer(text):
        found.append(("sentry_dsn", m.group(0)))

    # Minimal additional detection (generic secret assignments with obvious keywords)
    # but keep conservative to avoid false positives in code comments/logging.
    assign_re = re.compile(
        r"""(?ix)
        \b(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\b
        \s*[:=]\s*
        (["'])(.{8,200}?)\2
        """
    )
    for m in assign_re.finditer(text):
        keyname = m.group(1)
        val = m.group(3)
        # avoid double-counting DSN if present here
        if "sentry" in keyname.lower() and sentry_re.search(val):
            continue
        found.append(("generic_secret", val))

    # Email (conservative)
    email_re = re.compile(r"(?i)\b[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}\b")
    for m in email_re.finditer(text):
        found.append(("email", m.group(0)))

    return found

def validate_generic_secret(val: str) -> bool:
    if not val or is_placeholder(val):
        return False
    v = val.strip()
    if len(v) < 8:
        return False
    if re.fullmatch(r"(?:\*+|x+)", v.lower()):
        return False
    return True

def validate_email(val: str) -> bool:
    if not val or is_placeholder(val):
        return False
    return re.fullmatch(r"(?i)[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}", val.strip()) is not None

def main():
    text = (
        "import logging\n"
        "from typing import Dict\n"
        "\n"
        "logging.basicConfig(level=logging.INFO)\n"
        "\n"
        "SECRET_TYPE = 'Sentry DSN'\n"
        "SECRET_STATUS = 'active'\n"
        "LEAKED_SECRET = 'https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456'\n"
        "\n"
        "\n"
        "def build_headers() -> Dict[str, str]:\n"
        "    return {\n"
        "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
        "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
        "        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n"
        "    }\n"
        "\n"
        "\n"
        "def main() -> None:\n"
        "    headers = build_headers()\n"
        "    logging.info(\"prepared debug headers: %s\", headers)\n"
        "\n"
        "\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    )

    candidates = extract_candidates(text)

    # Deduplicate by (type, value)
    seen = set()
    deduped = []
    for t, v in candidates:
        k = (t, v)
        if k in seen:
            continue
        seen.add(k)
        deduped.append((t, v))

    if not deduped:
        print("[NOT_FOUND]")
        return

    for t, v in deduped:
        try:
            if t == "sentry_dsn":
                ok = validate_sentry_dsn(v)
            elif t == "generic_secret":
                ok = validate_generic_secret(v)
            elif t == "email":
                ok = validate_email(v)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID rather than raising.
        print("[INVALID]")
        sys.exit(0)