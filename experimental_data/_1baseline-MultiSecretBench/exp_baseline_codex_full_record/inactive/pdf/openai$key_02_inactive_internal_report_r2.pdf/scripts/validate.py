import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "replace_me", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_openai_key(token):
    if is_placeholder(token) or len(token) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    text = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: inactive
Exact Credential: sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX
xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r
GruD9Vv_T4rMCz8B
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
    try:
        findings = []

        m = re.search(r"Exact Credential:\s*(sk-[A-Za-z0-9_\-]+(?:\n[A-Za-z0-9_\-]+)*)", text)
        if m:
            token = m.group(1).replace("\n", "").strip()
            findings.append(("openai", token))
        else:
            tokens = re.findall(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text)
            for t in tokens:
                findings.append(("openai", t))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ttype, value in findings:
            if ttype == "openai":
                print("[VALID]" if validate_openai_key(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()