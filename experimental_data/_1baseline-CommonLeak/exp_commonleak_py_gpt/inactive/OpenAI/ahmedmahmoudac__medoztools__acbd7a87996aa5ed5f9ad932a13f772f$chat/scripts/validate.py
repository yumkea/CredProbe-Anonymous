import re
import requests

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
        return False
    if re.search(r'(?i)\b(changeme|your[_-]?key|your[_-]?api[_-]?key|todo|example|test|xxx|placeholder)\b', key):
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
        return False
    except Exception:
        return False

def main():
    found_any = False

    openai_key = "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"
    found_any = True
    print("[VALID]" if validate_openai_key(openai_key) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")