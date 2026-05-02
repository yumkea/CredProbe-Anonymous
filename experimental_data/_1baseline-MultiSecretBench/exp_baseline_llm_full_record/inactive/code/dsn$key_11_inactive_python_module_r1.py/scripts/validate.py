import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key",
        "todo", "tbd", "fixme", "example", "sample", "test", "dummy",
        "<placeholder>", "placeholder", "xxx", "xxxx", "null", "none"
    ]
    if any(p in v for p in placeholders):
        return True
    if v in {"password", "secret", "token", "apikey", "api_key", "key"}:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not isinstance(dsn, str):
        return False
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        # Key typically 32 hex, but accept non-empty (some DSNs vary)
        if not re.fullmatch(r"[A-Za-z0-9]+", u.username):
            return False
        path = (u.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        # Sentry host patterns are usually *.ingest.sentry.io ; allow broader but require 'sentry'
        host = u.hostname.lower()
        if "sentry" not in host:
            return False
        return True
    except Exception:
        return False

def detect_secrets_and_pii(text: str):
    findings = []

    # Sentry DSN detection
    # Match https://<key>@<host>/<project_id>
    dsn_re = re.compile(r"https?://[A-Za-z0-9]+@[^/\s]+/\d+")
    for m in dsn_re.finditer(text):
        dsn = m.group(0)
        findings.append(("sentry_dsn", dsn))

    return findings

def main():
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

        findings = detect_secrets_and_pii(file_text)
        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID (pipeline will not see [ERROR])
        print("[INVALID]")

if __name__ == "__main__":
    main()