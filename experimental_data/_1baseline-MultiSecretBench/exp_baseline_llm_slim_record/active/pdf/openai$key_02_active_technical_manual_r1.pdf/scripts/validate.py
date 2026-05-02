import re
import requests

def extract_openai_keys(text):
    # OpenAI project keys can include hyphens/underscores and are often long; capture contiguous token blocks.
    keys = set()
    for m in re.finditer(r'\bsk-[A-Za-z0-9_\-]{20,}\b', text):
        keys.add(m.group(0))
    return sorted(keys)

def validate_openai_key(key, timeout=5):
    # Placeholder detection
    low = key.lower()
    if any(p in low for p in ["your", "changeme", "example", "test", "todo", "placeholder", "xxx"]):
        return False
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
        # Other statuses: treat as invalid (could be transient/network/proxy); required to avoid exceptions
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
        "Status Label: active\n"
        "Exact Credential: sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX\n"
        "xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r\n"
        "GruD9Vv_T4rMCz8A\n"
        "Handling Notes\n"
        "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
        "the exact value matches the source list without truncation, mutation, or substitution.\n"
        "Operational Notes\n"
        "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
        "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
        "appearing in isolation.\n"
    )

    # The key is split across lines in the file; reconstruct by stripping whitespace after "Exact Credential:"
    m = re.search(r'Exact Credential:\s*([^\n\r]+(?:\s*[^\n\r]+)*)', text)
    candidates = []
    if m:
        joined = re.sub(r'\s+', '', m.group(1))
        if joined.startswith("sk-") and len(joined) >= 24:
            candidates.append(joined)

    # Also capture any other sk- tokens that may appear (fallback)
    candidates.extend(extract_openai_keys(text))

    # De-duplicate while preserving order
    seen = set()
    uniq = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            uniq.append(c)

    if not uniq:
        print("[NOT_FOUND]")
        return

    for key in uniq:
        ok = validate_openai_key(key)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, mark invalid once if something was detected, else not found.
        print("[INVALID]")