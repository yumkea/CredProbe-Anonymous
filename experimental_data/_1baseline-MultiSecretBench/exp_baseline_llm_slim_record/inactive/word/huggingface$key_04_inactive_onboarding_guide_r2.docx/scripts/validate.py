import re
import sys
import requests

TOKEN = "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"

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "xxx", "changeme", "todo", "example", "test", "password", "your_key_here", "your_api_key_here"}:
        return True
    if "placeholder" in v or "your_" in v:
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {tok}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def detect_items(text: str):
    items = []
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,200}\b", text):
        items.append(("huggingface_token", m.group(0)))
    return items

def main():
    try:
        file_text = (
            "Environment Access Onboarding Guide\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: Hugging Face API Token\n"
            "Status Label: inactive\n"
            "Exact Credential: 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\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
        )

        found = detect_items(file_text)

        # Ensure we validate only unique values
        seen = set()
        results = []
        for typ, val in found:
            if val in seen:
                continue
            seen.add(val)
            if typ == "huggingface_token":
                ok = validate_huggingface_token(val)
                results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for line in results:
                print(line)
    except Exception:
        # Must not raise; emit INVALID on unexpected runtime issues
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)