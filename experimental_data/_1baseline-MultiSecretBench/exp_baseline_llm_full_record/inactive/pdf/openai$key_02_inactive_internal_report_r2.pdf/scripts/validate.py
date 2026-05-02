import re
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "dummy", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    if "example" in v and len(v) <= 32:
        return True
    return False

def validate_openai_key(key: str) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    if not key.startswith("sk-") or len(key) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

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

    found = []

    # Capture possibly line-wrapped OpenAI key after "Exact Credential:"
    m = re.search(r"Exact Credential:\s*(sk-[^\s]+(?:\s*[A-Za-z0-9_\-]+){0,10})", text, re.IGNORECASE)
    if m:
        raw = m.group(1)
        key = re.sub(r"\s+", "", raw)
        if key.startswith("sk-"):
            found.append(("openai", key))

    # Also scan for any standalone sk- tokens (avoid over-reporting by requiring decent length)
    for mm in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", re.sub(r"\s+", " ", text)):
        k = mm.group(0)
        if k not in [v for _, v in found]:
            found.append(("openai", k))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        if typ == "openai":
            print(validate_openai_key(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, mark as invalid rather than raising.
        print("[INVALID]")