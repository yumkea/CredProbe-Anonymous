import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_token_here",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "dummy", "replace_me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x*_\-]{6,}", v or ""):
        return True
    return False

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not isinstance(token, str) or not token.startswith("hf_"):
        return False
    if len(token) < 20 or len(token) > 200:
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from provided file content
    hf_token = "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"

    results = []
    try:
        if hf_token and hf_token.startswith("hf_"):
            found_any = True
            results.append("[VALID]" if validate_hf_token(hf_token) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in results:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if anything unexpected happens, mark invalid and exit 0.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)