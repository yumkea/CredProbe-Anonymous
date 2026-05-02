import re
import sys
import base64
import json
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username
        if not re.fullmatch(r"[a-fA-F0-9]{32}", key):
            return False
        host = u.hostname or ""
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        if not host.startswith("o"):
            return False
        org_part = host.split(".ingest.", 1)[0]
        if not re.fullmatch(r"o\d+", org_part):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsns(text: str):
    dsns = []
    pat = re.compile(r"https?://[^\s<>\"]+@[^/\s<>\"]+/[0-9]+")
    for m in pat.finditer(text):
        candidate = m.group(0).rstrip(").,;\"'")
        if "ingest" in candidate and "sentry.io" in candidate:
            dsns.append(candidate)
    return dsns

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    findings = []

    dsns = extract_sentry_dsns(text)
    for dsn in dsns:
        findings.append(("sentry_dsn", dsn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; if something unexpected happens, mark invalid generically.
        print("[INVALID]")
        sys.exit(0)