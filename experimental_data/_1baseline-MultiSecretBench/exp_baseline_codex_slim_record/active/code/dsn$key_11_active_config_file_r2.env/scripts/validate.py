import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none", ""
    }
    return s in placeholders

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip().strip('"').strip("'"))
        if p.scheme != "https":
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not userinfo or not re.fullmatch(r"[a-fA-F0-9]{32}", userinfo):
            return False
        if "ingest" not in host or "sentry.io" not in host:
            return False
        project = p.path.strip("/")
        if not re.fullmatch(r"\d{6,20}", project):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content_values = {
            "APP_NAME": "shadowforge",
            "SECRET_TYPE": "Sentry DSN",
            "SECRET_STATUS": "active",
            "LEAKED_SECRET": "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "FEATURE_CAPTURE": "true",
            "REQUEST_TIMEOUT": "30",
        }

        findings = []

        leaked = content_values.get("LEAKED_SECRET", "")
        if leaked and not is_placeholder(leaked):
            findings.append(("sentry_dsn", leaked))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()