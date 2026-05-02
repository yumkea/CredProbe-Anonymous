import re
import base64
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "replace_me", "replace-me", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if "your " in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": "Bearer " + key},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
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

        candidates = []
        for m in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text):
            candidates.append(m.group(0))

        # Join wrapped OpenAI key if it spans lines (common in PDFs)
        joined_match = re.search(r"Exact Credential:\s*(sk-[^\s]+)\s*\n([A-Za-z0-9_\-]+)\s*\n([A-Za-z0-9_\-]+)", text)
        if joined_match:
            joined = joined_match.group(1) + joined_match.group(2) + joined_match.group(3)
            if joined.startswith("sk-") and len(joined) >= 20:
                candidates.append(joined)

        # Deduplicate while preserving order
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

    except Exception:
        # Must not crash; treat as invalid finding set (no extra labels)
        # If we can't even parse, output NOT_FOUND would be misleading; output INVALID as conservative.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()