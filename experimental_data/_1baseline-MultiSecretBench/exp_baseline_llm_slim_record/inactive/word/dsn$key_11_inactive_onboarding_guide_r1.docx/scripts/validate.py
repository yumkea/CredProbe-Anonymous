import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "example", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if "placeholder" in v or "example" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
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
            public_key, _ = userinfo.split(":", 1)
        else:
            public_key = userinfo
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", public_key):
            return False
        host = hostport.split(":", 1)[0]
        if not host or "." not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{5,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        # Embedded secret from provided file content
        sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

        if sentry_dsn and ("sentry.io" in sentry_dsn):
            findings.append(("sentry_dsn", sentry_dsn))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(value)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()