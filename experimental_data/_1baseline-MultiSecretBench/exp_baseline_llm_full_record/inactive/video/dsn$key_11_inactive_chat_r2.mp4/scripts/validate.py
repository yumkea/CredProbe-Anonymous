import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "put_", "insert_"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False

        userinfo, hostport = u.netloc.split("@", 1)
        if not userinfo:
            return False
        if ":" in userinfo:
            public_key = userinfo.split(":", 1)[0]
        else:
            public_key = userinfo

        public_key = public_key.strip()
        if not re.fullmatch(r"[a-fA-F0-9]{20,64}", public_key):
            return False

        host = hostport.split(":", 1)[0].strip().lower()
        if not host:
            return False
        # Typical Sentry: o<org>.ingest.sentry.io ; accept regional variants too
        if "sentry.io" not in host:
            return False

        project_id = u.path.strip("/").split("/")[0] if u.path else ""
        if not re.fullmatch(r"\d{6,}", project_id):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found = []

        # Extracted from provided file content
        sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        found.append(("sentry_dsn", sentry_dsn))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; output INVALID for safety
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()