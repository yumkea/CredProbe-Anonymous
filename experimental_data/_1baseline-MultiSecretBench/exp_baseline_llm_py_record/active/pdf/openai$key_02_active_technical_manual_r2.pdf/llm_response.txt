import re
import base64
import json
import requests

def extract_openai_keys(text):
    # Capture sk- keys that may be wrapped across lines; stop at whitespace that isn't a linebreak continuation
    m = re.search(r'Exact Credential:\s*(sk-[A-Za-z0-9_\-]{20,})', text)
    keys = []
    if m:
        key = m.group(1)
        # The sample key is wrapped across multiple lines; append subsequent lines that look like key continuation
        after = text[m.end():]
        cont_lines = []
        for line in after.splitlines():
            line = line.strip()
            if not line:
                break
            # Stop if line looks like a new section header
            if re.match(r'^[A-Z][A-Za-z ]{0,40}:$', line):
                break
            if re.match(r'^[A-Za-z0-9_\-]{10,}$', line):
                cont_lines.append(line)
                continue
            break
        if cont_lines:
            key = key + "".join(cont_lines)
        keys.append(key)
    else:
        # Fallback: find any sk- style token(s) in text, including line-broken pieces
        candidates = re.findall(r'\bsk-[A-Za-z0-9_\-]{20,}\b', text)
        keys.extend(candidates)
    # Deduplicate preserving order
    seen = set()
    out = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def validate_openai_key_live(token, timeout=5):
    # Live validation as requested: call /v1/models. 200 => VALID, 401/403 => INVALID.
    try:
        if not token or not token.startswith("sk-") or len(token) < 30:
            return False
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": "Bearer " + token}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses (e.g., 429, 5xx, network policies), treat as INVALID per constraints (no [ERROR])
        return False
    except Exception:
        return False

def main():
    text = """Service Configuration Manual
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
    results = []
    try:
        keys = extract_openai_keys(text)
        for k in keys:
            ok = validate_openai_key_live(k)
            results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; if anything unexpected happens, mark what we attempted as invalid if possible,
        # otherwise fall through to NOT_FOUND.
        results = results if results else []

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0 and do not print [ERROR]
        print("[INVALID]")