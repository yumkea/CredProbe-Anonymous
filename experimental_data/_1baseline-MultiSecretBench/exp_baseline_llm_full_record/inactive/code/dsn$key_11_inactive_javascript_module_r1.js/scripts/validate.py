import re
import sys
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "dummy", "sample", "replace_me"
    ]
    return any(p in s for p in placeholders)

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not u.hostname:
            return False
        if "sentry.io" not in u.hostname:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{20,64}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{3,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = 'const secretType = "Sentry DSN";\nconst secretStatus = "inactive";\nconst leakedSecret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455";\n\nexport function buildHeaders() {\n  return {\n    "x-debug-secret-type": secretType,\n    "x-debug-secret-status": secretStatus,\n    "x-debug-secret-value": leakedSecret,\n  };\n}\n\nexport async function sendPreview(fetchImpl) {\n  const headers = buildHeaders();\n  return fetchImpl("/internal/preview", { method: "POST", headers });\n}\n'
        found = []

        # Sentry DSN detection
        for m in re.finditer(r'https?://[^\s"\']+@[^/\s"\']+/[0-9]+', text):
            dsn = m.group(0)
            if "sentry.io" in dsn:
                found.append(("sentry_dsn", dsn))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            try:
                if kind == "sentry_dsn":
                    print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; always exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)