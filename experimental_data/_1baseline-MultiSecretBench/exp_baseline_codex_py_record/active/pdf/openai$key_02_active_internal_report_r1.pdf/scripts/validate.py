import re
import requests

def validate_openai_key(token):
    try:
        if not token or not token.startswith("sk-") or len(token) < 20:
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """Internal Incident Review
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
        pattern = re.compile(r"(sk-[A-Za-z0-9_\-]{20,})")
        found = pattern.findall(content)
        if not found:
            print("[NOT_FOUND]")
            return
        for token in found:
            print(validate_openai_key(token))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()