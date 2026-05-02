import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not re.fullmatch(r"[a-fA-F0-9]{32}", userinfo):
            return False
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        project = p.path.strip("/")
        if not re.fullmatch(r"\d{6,}", project):
            return False
        org_match = re.search(r"^o\d+\.", host)
        if not org_match:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        findings = [leaked_secret] if leaked_secret else []
        if not findings:
            print("[NOT_FOUND]")
            return
        for dsn in findings:
            print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()