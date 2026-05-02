import re
import sys
import requests

TOKEN = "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"

def validate_huggingface_token(token: str) -> str:
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 10:
        return "[INVALID]"
    low = token.strip().lower()
    placeholders = {
        "hf_your_token_here", "hf_your_api_key_here", "hf_example", "hf_test",
        "your_token_here", "your_api_key_here", "changeme", "todo", "xxx", "<placeholder>"
    }
    if low in placeholders or any(p in low for p in ["your_", "changeme", "placeholder", "example", "todo", "xxxxx"]):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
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
    try:
        found_any = False
        out_lines = []

        if re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", TOKEN or ""):
            found_any = True
            out_lines.append(validate_huggingface_token(TOKEN))

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in out_lines:
            print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()