import re
import base64
import json
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key", "yourapikey", "dummy", "sample", "none", "null"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_aws_access_key(k: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", k or "") is not None

def validate_aws_secret_key(k: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", k or "") is not None

def validate_openai_key_live(k: str) -> bool:
    if not k or not k.startswith("sk-"):
        return False
    if is_placeholder(k):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []
    try:
        aws_access_key = "AKIAQJYDURIUH7ASYGEB"
        aws_secret_key = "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"
        openai_key = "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"

        # AWS Access Key
        results.append("[VALID]" if validate_aws_access_key(aws_access_key) else "[INVALID]")
        # AWS Secret Key
        results.append("[VALID]" if validate_aws_secret_key(aws_secret_key) else "[INVALID]")
        # OpenAI API Key (live check)
        results.append("[VALID]" if validate_openai_key_live(openai_key) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; classify caught runtime issues as invalid checks
        if not results:
            print("[INVALID]")
        else:
            for _ in results:
                print("[INVALID]")

if __name__ == "__main__":
    main()