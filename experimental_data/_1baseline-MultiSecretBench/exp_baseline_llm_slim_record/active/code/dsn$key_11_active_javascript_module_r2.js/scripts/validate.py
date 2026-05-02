import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "xxx", "placeholder", "<placeholder>",
        "replace_me", "replace-me", "dummy"
    ]
    if not v:
        return True
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "insert_", "insert-", "replace_", "replace-"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-fA-F0-9]{32}", key):
            return False
        host = u.hostname or ""
        if not host:
            return False
        if ".ingest." not in host and not host.startswith("ingest."):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def extract_secrets_and_pii(text: str):
    found = []

    # Sentry DSN
    for m in re.finditer(r"https?://[^\s\"']+@[^/\s\"']+/[0-9]+", text):
        dsn = m.group(0)
        if "sentry" in dsn or ".ingest." in dsn:
            found.append(("sentry_dsn", dsn))

    return found

def main():
    try:
        file_text = (
            'const secretType = "Sentry DSN";\n'
            'const secretStatus = "active";\n'
            'const leakedSecret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456";\n'
            '\n'
            'export function buildHeaders() {\n'
            '  return {\n'
            '    "x-debug-secret-type": secretType,\n'
            '    "x-debug-secret-status": secretStatus,\n'
            '    "x-debug-secret-value": leakedSecret,\n'
            '  };\n'
            '}\n'
            '\n'
            'export async function sendPreview(fetchImpl) {\n'
            '  const headers = buildHeaders();\n'
            '  return fetchImpl("/internal/preview", { method: "POST", headers });\n'
            '}\n'
        )

        items = extract_secrets_and_pii(file_text)
        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in items:
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(value)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()