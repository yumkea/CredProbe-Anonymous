import re
import sys
import requests

def normalize_openai_key(text: str) -> str:
    m = re.search(r'Exact Credential:\s*(sk-[\s\S]+?)(?:\n[A-Z][A-Za-z ]+?:|\nHandling Notes|\nOperational Notes|\Z)', text)
    if not m:
        return ""
    s = m.group(1)
    s = re.sub(r'\s+', '', s)
    return s

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "redacted", "dummy"
    ]
    return any(p in t for p in placeholders) or t in {"", "null", "none"}

def validate_openai_key_live(key: str, timeout: float = 5.0) -> str:
    if not key or not key.startswith("sk-") or len(key) < 20 or is_placeholder(key):
        return "[INVALID]"
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    file_text = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: active
Exact Credential: sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX
xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r
GruD9Vv_T4rMCz8A
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
    found_any = False

    key = normalize_openai_key(file_text)
    if key:
        found_any = True
        print(validate_openai_key_live(key))

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)