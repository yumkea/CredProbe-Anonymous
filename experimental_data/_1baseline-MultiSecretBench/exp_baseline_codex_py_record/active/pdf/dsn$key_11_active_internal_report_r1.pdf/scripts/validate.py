import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "ingest" not in p.hostname or "sentry" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    results = []

    content = (
        "Internal Incident Review\n"
        "Context\n"
        "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
        "while preserving a single exact credential string for verification.\n"
        "Credential Snapshot\n"
        "Secret Type: Sentry DSN\n"
        "Status Label: active\n"
        "Exact Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry\n"
        ".io/4510736758931456\n"
    )

    dsn_pattern = re.compile(r'https://[A-Za-z0-9]+@[A-Za-z0-9\.\-]*ingest[A-Za-z0-9\.\-]*sentry\s*\n?\s*\.io/\d+')
    matches = dsn_pattern.findall(content)

    for m in matches:
        normalized = re.sub(r"\s*\n\s*", "", m)
        normalized = normalized.replace(" ", "")
        if is_valid_sentry_dsn(normalized):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")