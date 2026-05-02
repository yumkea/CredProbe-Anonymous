import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not isinstance(dsn, str):
        return False
    dsn = dsn.strip().strip('"').strip("'")
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32,64}", u.username or ""):
            return False
        if not u.hostname:
            return False
        if "sentry.io" not in (u.hostname.lower()):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        if not re.search(r"^o\d+\.ingest(\.|-)", u.hostname.lower()):
            return False
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    found = []
    lines = text.splitlines()
    for line in lines:
        m = re.match(r"\s*([A-Z0-9_]+)\s*=\s*(.+?)\s*$", line)
        if not m:
            continue
        key = m.group(1)
        val = m.group(2).strip()
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        if key == "LEAKED_SECRET":
            found.append(("sentry_dsn", val))
    return found

def main():
    try:
        file_text = (
            "APP_NAME=shadowforge\n"
            "APP_ENV=production\n"
            "LOG_LEVEL=info\n"
            "FEATURE_FLAG_SCREEN_CAPTURE=true\n"
            "SECRET_TYPE=\"Sentry DSN\"\n"
            "SECRET_STATUS=\"inactive\"\n"
            "LEAKED_SECRET=\"https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455\"\n"
            "CACHE_TTL_SECONDS=300\n"
            "REQUEST_TIMEOUT=30\n"
        )

        candidates = extract_candidates(file_text)
        if not candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        any_printed = False
        for typ, val in candidates:
            ok = False
            try:
                if typ == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
            except Exception:
                ok = False

            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            any_printed = True

        if not any_printed:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()