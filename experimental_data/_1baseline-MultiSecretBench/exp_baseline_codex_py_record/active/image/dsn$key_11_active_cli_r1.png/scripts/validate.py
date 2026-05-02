import re
from urllib.parse import urlparse

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "undefined", "sample"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_sentry_dsn(dsn):
    if not dsn or is_placeholder(dsn):
        return False
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "ingest" not in p.hostname or "sentry.io" not in p.hostname:
            return False
        project_id = p.path.strip("/")
        if not re.fullmatch(r"\d{6,}", project_id):
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", p.username):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret_value = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

        findings = []
        if leaked_secret_value:
            findings.append(("sentry_dsn", leaked_secret_value))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()