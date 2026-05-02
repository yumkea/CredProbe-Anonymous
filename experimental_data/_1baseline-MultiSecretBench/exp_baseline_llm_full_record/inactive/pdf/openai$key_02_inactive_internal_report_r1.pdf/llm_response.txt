import re
import sys
import requests

def extract_openai_keys(text):
    candidates = set()
    pattern = re.compile(r"sk-[A-Za-z0-9_\-]{20,}")
    for m in pattern.finditer(text):
        candidates.add(m.group(0))
    return list(candidates)

def validate_openai_key_live(key, timeout=5):
    try:
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    text = (
        "Internal Incident Review\n"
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

    found_any = False
    keys = extract_openai_keys(text)

    if not keys:
        print("[NOT_FOUND]")
        return

    for key in keys:
        found_any = True
        ok = validate_openai_key_live(key)
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)