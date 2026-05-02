import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "example", "sample", "test",
        "<placeholder>", "placeholder", "xxxx", "xxx", "redacted", "insert", "replace"
    ]
    if v in placeholders:
        return True
    if "your " in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        # Sentry DSN key is typically 32 hex; allow hex-ish 16-64
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        if not u.path or u.path == "/":
            return False
        project_id = u.path.strip("/").split("/")[0]
        if not re.fullmatch(r"\d{5,20}", project_id):
            return False
        host = u.hostname.lower()
        if "sentry.io" not in host:
            return False
        if ".ingest." not in host and not host.startswith("ingest."):
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsns(text: str):
    # Capture likely DSN URL strings
    pattern = re.compile(r"https?://[^\s<>'\"]+")
    out = []
    for m in pattern.finditer(text):
        url = m.group(0).strip().rstrip(").,;]")
        if "sentry.io" in url.lower() and "@o" in url.lower() and "/ingest" in url.lower():
            out.append(url)
    # de-dup preserving order
    seen = set()
    dedup = []
    for x in out:
        if x not in seen:
            seen.add(x)
            dedup.append(x)
    return dedup

def main():
    try:
        file_text = (
            "Quarterly Report\n"
            "Project: ShadowForge\n"
            "Secret Type: Sentry DSN\n"
            "Status Label: active\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        findings = []

        dsns = extract_sentry_dsns(file_text)
        for dsn in dsns:
            findings.append(("sentry_dsn", dsn))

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
        # Must not crash; treat as invalid if something unexpected happens
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()