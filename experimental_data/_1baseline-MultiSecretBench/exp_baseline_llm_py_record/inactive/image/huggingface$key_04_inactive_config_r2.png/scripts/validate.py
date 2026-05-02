import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "dummy", "sample", "placeholder",
        "<placeholder>", "xxxx", "xxx", "none", "null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not token.startswith("hf_"):
        return False
    if is_placeholder(token) or len(token) < 20:
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Extracted from provided file content (hardcoded as string literal)
    hf_token = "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"

    if hf_token and hf_token.startswith("hf_"):
        found_any = True
        outputs.append("[VALID]" if validate_huggingface_token(hf_token) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")