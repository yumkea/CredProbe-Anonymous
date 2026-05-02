import re, sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme","change_me","your_key_here","yourapikeyhere","your_api_key_here",
        "your-token-here","your_token_here","yourpassword","your_password",
        "todo","tbd","xxx","xxxx","example","test","sample","placeholder","<placeholder>"
    ]
    return s2 in placeholders or any(p in s2 for p in ["<", ">", "your_", "insert_", "replace_me"])

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-f0-9]{32}", key):
            return False
        host = (u.hostname or "").strip()
        if not host:
            return False
        if "ingest.sentry.io" not in host:
            return False
        path = (u.path or "").strip()
        m = re.fullmatch(r"/(\d+)", path)
        if not m:
            return False
        if not (6 <= len(m.group(1)) <= 20):
            return False
        return True
    except Exception:
        return False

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

        found = []

        # Sentry DSN detection
        dsn_candidates = re.findall(r"https?://[^\s\"']+@[^\\s\"']+/[0-9]+", file_text)
        for dsn in dsn_candidates:
            if validate_sentry_dsn(dsn):
                found.append(("[VALID]", "sentry_dsn"))
            else:
                found.append(("[INVALID]", "sentry_dsn"))

        if not found:
            print("[NOT_FOUND]")
            return

        for label, _ in found:
            print(label)
    except Exception:
        # Must not crash; treat as invalid result if something unexpected happens
        print("[INVALID]")

if __name__ == "__main__":
    main()