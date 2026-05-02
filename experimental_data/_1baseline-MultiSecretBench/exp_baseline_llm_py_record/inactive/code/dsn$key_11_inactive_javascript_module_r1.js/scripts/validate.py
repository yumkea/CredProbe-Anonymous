import re, sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "dummy", "redacted", "not_set", "unset", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<your", "your_", "replace_me", "replace-me"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if u.password is not None:
            return False
        path = (u.path or "").strip("/")
        if not path:
            return False
        if not re.fullmatch(r"\d{6,}", path):
            return False
        if not re.fullmatch(r"[a-f0-9]{16,64}", u.username.lower()):
            return False
        host = u.hostname.lower()
        if "sentry.io" not in host:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        text = (
            'const secretType = "Sentry DSN";\n'
            'const secretStatus = "inactive";\n'
            'const leakedSecret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455";\n'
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

        # Extract Sentry DSN candidates
        dsn_candidates = set(re.findall(r'https?://[^\s"\'<>]+@[^/\s"\'<>]+/\d{6,}', text))
        for dsn in sorted(dsn_candidates):
            results.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; treat as invalid if something unexpected happens
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()