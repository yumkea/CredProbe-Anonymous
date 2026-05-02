import re
import requests

def extract_openai_key(text):
    # Capture across wrapped lines/spaces after sk-proj-
    m = re.search(r'(sk-proj-[A-Za-z0-9_\-]+(?:\s*[A-Za-z0-9_\-]+)*)', text)
    if not m:
        return None
    key = re.sub(r'\s+', '', m.group(1))
    return key

def is_placeholder(val):
    v = val.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "placeholder"
    }
    return v in placeholders

def validate_openai_key(key):
    try:
        if not key or len(key) < 20 or is_placeholder(key):
            return False
        if not re.fullmatch(r'sk-[A-Za-z0-9_\-]+', key):
            return False
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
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
appearing in isolation."""
        key = extract_openai_key(file_text)
        if not key:
            print("[NOT_FOUND]")
            return
        print("[VALID]" if validate_openai_key(key) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()