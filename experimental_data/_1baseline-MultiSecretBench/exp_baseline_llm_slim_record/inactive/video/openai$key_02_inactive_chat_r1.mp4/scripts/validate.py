import re
import sys

import requests


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "xxx",
        "changeme",
        "change_me",
        "your_key_here",
        "your-api-key",
        "your_api_key",
        "todo",
        "<placeholder>",
        "placeholder",
        "example",
        "test",
        "sample",
        "sk-proj-",
        "sk-proi-",
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= len(p) + 5:
            return True
    return False


def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if not key.startswith("sk-") or len(key) < 20:
        return False
    if is_placeholder(key):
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
        # Other status codes (429/500/etc.): treat as invalid under conservative policy
        return False
    except Exception:
        return False


def main():
    # Extracted from provided file content
    candidates = [
        "sk-proi-",
        "sk-proj-",
        "sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd",
        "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",
        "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",
        "sk-proj-URJNInxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhlREnK9tCArYt3BlbkFJqGRMLcwfOamzYTKALGlcCdyCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B",
    ]

    # De-duplicate while preserving order
    seen = set()
    keys = []
    for k in candidates:
        if k not in seen:
            seen.add(k)
            keys.append(k)

    found_any = False
    outputs = []

    for k in keys:
        if not k.startswith("sk-"):
            continue
        found_any = True
        if is_placeholder(k):
            outputs.append("[INVALID]")
            continue
        ok = validate_openai_key(k)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; conservative output
        print("[INVALID]")
        sys.exit(0)