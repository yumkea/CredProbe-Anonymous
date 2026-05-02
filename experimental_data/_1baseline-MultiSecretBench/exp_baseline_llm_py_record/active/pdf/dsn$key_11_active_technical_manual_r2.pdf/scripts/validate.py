import re, sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_token_here", "yourtoken", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "sample", "test", "dummy", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "placeholder", "redacted"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    u = urlparse(dsn.strip())
    if u.scheme not in ("http", "https"):
        return False
    if not u.username:
        return False
    if not re.fullmatch(r"[a-f0-9]{32}", u.username.strip(), re.IGNORECASE):
        return False
    host = (u.hostname or "").strip()
    if not host:
        return False
    if "ingest" not in host or "sentry" not in host:
        return False
    path = (u.path or "").strip()
    m = re.fullmatch(r"/(\d+)", path)
    if not m:
        return False
    if len(m.group(1)) < 6:
        return False
    return True

def extract_candidates(text: str):
    cands = []
    for m in re.finditer(r"https?://[^\s]+", text):
        cands.append(m.group(0))
    return cands

def main():
    content = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Sentry DSN
Status Label: active
Exact Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry
.io/4510736758931456
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
    # Repair known line-break in the DSN host within the provided content
    content = content.replace("us.sentry\n.io", "us.sentry.io")

    found_any = False
    outputs = []

    try:
        for cand in extract_candidates(content):
            if "sentry" in cand and "@o" in cand:
                found_any = True
                try:
                    outputs.append("[VALID]" if validate_sentry_dsn(cand) else "[INVALID]")
                except Exception:
                    outputs.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; if something unexpected happens, under-report as NOT_FOUND rather than erroring out.
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()