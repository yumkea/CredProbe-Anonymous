import re
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxxxx", "xxx"
    ]
    if v in placeholders:
        return True
    if v.startswith("sk-proj-") and len(v) <= len("sk-proj-") + 3:
        return True
    if v.startswith("sk-proi-") and len(v) <= len("sk-proi-") + 3:
        return True
    if v.endswith("-") and len(v) <= 12:
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> str:
    try:
        if is_placeholder(key):
            return "[INVALID]"
        if not key.startswith("sk-") or len(key) < 20:
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Extracted from provided file content
    candidates = [
        "sk-proi-",
        "sk-proj-",
        "sk-proj-",
        "sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd",
        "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",
        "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",
        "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",
        "sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tCArYt3BlbkFJqGRMLcwfOamzYTKALGlcCdyCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A",
        # Reconstructed multiline split instance
        "sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlIREnK9tcAryT3BlbkFJqGRMLcwfOamzYTKALGlcCdyCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A",
    ]

    # Deduplicate while preserving order
    seen = set()
    keys = []
    for c in candidates:
        c = c.strip()
        if c and c not in seen:
            seen.add(c)
            keys.append(c)

    # Additionally, try to detect any sk-* token patterns within the text literal itself (defensive)
    text_blob = "\n".join(candidates)
    for m in re.finditer(r"\bsk-[A-Za-z0-9_\-]{5,}\b", text_blob):
        v = m.group(0)
        if v not in seen:
            seen.add(v)
            keys.append(v)

    if not keys:
        print("[NOT_FOUND]")
        return

    for k in keys:
        print(validate_openai_key(k))

if __name__ == "__main__":
    main()