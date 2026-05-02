import re
import requests

TIMEOUT = 5

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=TIMEOUT,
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
        found = []

        openai_key = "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"
        if re.match(r"^sk-[A-Za-z0-9_\-]{10,}$", openai_key):
            found.append(("openai_key", openai_key))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            ok = validate_openai_key(val)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()