import re
import requests

def extract_openai_keys(text):
    # Keys can be broken by newlines in PDFs; accept whitespace inside and then normalize.
    candidates = []
    for m in re.finditer(r'\bsk-[A-Za-z0-9_\- \r\n]{20,}\b', text):
        raw = m.group(0)
        key = re.sub(r'\s+', '', raw)
        # tighten: OpenAI keys are usually reasonably long
        if key.startswith("sk-") and len(key) >= 40:
            candidates.append(key)
    # de-dup while preserving order
    seen = set()
    out = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def validate_openai_key(key, timeout=5):
    # Live validation via models endpoint
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses (e.g., 429, 5xx), treat as invalid to avoid false "valid"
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
appearing in isolation.
"""

    keys = extract_openai_keys(text)

    if not keys:
        print("[NOT_FOUND]")
        return

    for k in keys:
        ok = validate_openai_key(k)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid output (pipeline will not label as ERROR)
        print("[INVALID]")