import re
import sys
import requests

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
        return False
    # Avoid obvious placeholders
    if re.search(r"(your[_-]?key|changeme|todo|example|test|placeholder|xxx)", key, re.IGNORECASE):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        # For other codes (5xx, 429, etc.), treat as invalid per requirement (no extra labels allowed)
        return False
    except Exception:
        return False

def main() -> None:
    found = []

    leaked_secret = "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"
    found.append(("openai_api_key", leaked_secret))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, val in found:
        ok = validate_openai_key(val)
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for the item if something unexpected happens.
        sys.stdout.write("[INVALID]\n")