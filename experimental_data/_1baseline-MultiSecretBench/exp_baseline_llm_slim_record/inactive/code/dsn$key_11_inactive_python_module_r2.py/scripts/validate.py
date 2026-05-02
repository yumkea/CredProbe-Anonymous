import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "sample", "test", "dummy", "notset", "none", "null"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    if len(dsn) < 20:
        return False
    u = urlparse(dsn)
    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname:
        return False
    if not u.username:
        return False
    # Sentry DSN typically has no password; username is public key (hex-like)
    if u.password:
        return False
    # project id in path: /<digits>
    path = (u.path or "").strip("/")
    if not path or not re.fullmatch(r"\d+", path):
        return False
    # Public key in DSN is typically 32 hex chars; allow broader but require sane token
    if not re.fullmatch(r"[A-Za-z0-9]{16,64}", u.username):
        return False
    # Host usually contains "sentry.io" but allow custom; require at least one dot
    if "." not in u.hostname:
        return False
    return True

def main():
    outputs = []
    try:
        file_text = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'Sentry DSN'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455'\n"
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

        # Extract Sentry DSN-like strings
        dsn_candidates = []
        # Prefer explicit assignment to LEAKED_SECRET
        m = re.search(r"LEAKED_SECRET\s*=\s*'([^']+)'", file_text)
        if m:
            dsn_candidates.append(m.group(1).strip())

        # Also search generically for sentry-like DSNs
        for m2 in re.finditer(r"https?://[^\s'\"<>]+@[^/\s'\"<>]+/\d+", file_text):
            cand = m2.group(0).strip()
            if cand not in dsn_candidates:
                dsn_candidates.append(cand)

        for dsn in dsn_candidates:
            try:
                outputs.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; if something goes wrong but we couldn't validate, treat as not found/invalid.
        # Here, safest is NOT_FOUND only if nothing determinable; but we cannot print ERROR.
        try:
            if outputs:
                for line in outputs:
                    print(line)
            else:
                print("[NOT_FOUND]")
        except Exception:
            # Last resort: ensure exit code 0 by printing a single INVALID line.
            print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)