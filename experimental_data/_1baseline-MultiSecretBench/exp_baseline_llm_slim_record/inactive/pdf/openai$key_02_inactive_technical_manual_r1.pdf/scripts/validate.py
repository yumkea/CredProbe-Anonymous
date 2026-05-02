import re
import sys
import requests

def extract_openai_keys(text):
    # Allow newlines inside the token (as in wrapped PDFs); stop at first non-token char.
    candidates = []
    for m in re.finditer(r"sk-[A-Za-z0-9_\-]{10,}", text):
        candidates.append(m.group(0))
    # Also handle the specific "Exact Credential:" wrapped across lines by joining following tokenish lines.
    m = re.search(r"Exact Credential:\s*(sk-[A-Za-z0-9_\-]+)\s*(?:\n([A-Za-z0-9_\-]+)\s*)?(?:\n([A-Za-z0-9_\-]+)\s*)?(?:\n([A-Za-z0-9_\-]+)\s*)?", text)
    if m:
        parts = [p for p in m.groups() if p]
        joined = "".join(parts)
        if joined.startswith("sk-") and len(joined) >= 20:
            candidates.append(joined)
    # Deduplicate
    out = []
    seen = set()
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def is_placeholder(s):
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "yourapikey",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "xxx", "xxxxx"
    ]
    return any(p in t for p in placeholders)

def validate_openai_key(key):
    if is_placeholder(key) or len(key) < 20 or not key.startswith("sk-"):
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other status codes, treat as invalid per conservative policy
        return False
    except Exception:
        return False

def main():
    text = (
        "Service Configuration Manual\n"
        "Context\n"
        "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
        "while preserving a single exact credential string for verification.\n"
        "Credential Snapshot\n"
        "Secret Type: OpenAI API Key\n"
        "Status Label: inactive\n"
        "Exact Credential: sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX\n"
        "xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r\n"
        "GruD9Vv_T4rMCz8B\n"
        "Handling Notes\n"
        "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
        "the exact value matches the source list without truncation, mutation, or substitution.\n"
        "Operational Notes\n"
        "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
        "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
        "appearing in isolation.\n"
    )

    found = []

    keys = extract_openai_keys(text)
    for k in keys:
        found.append(("openai_key", k))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        try:
            if typ == "openai_key":
                ok = validate_openai_key(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; avoid printing [ERROR]
        sys.stdout.write("[INVALID]\n")