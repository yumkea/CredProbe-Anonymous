import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not userinfo or not re.fullmatch(r"[a-fA-F0-9]{32}", userinfo):
            return False
        if "sentry.io" not in host:
            return False
        project = p.path.strip("/")
        if not project or not project.isdigit():
            return False
        if ".ingest." not in host:
            return False
        return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        if leaked_secret:
            outputs.append("[VALID]" if validate_sentry_dsn(leaked_secret) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")