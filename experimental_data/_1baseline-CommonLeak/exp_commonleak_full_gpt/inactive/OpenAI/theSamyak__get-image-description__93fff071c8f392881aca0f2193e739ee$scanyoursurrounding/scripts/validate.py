import re
import base64
import json
import requests

AWS_ACCESS_KEY = "AKIAQJYDURIUH7ASYGEB"
AWS_SECRET_KEY = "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"
OPENAI_API_KEY = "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"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
    "yourtoken", "your_token", "todo", "tbd", "example", "sample", "test", "testing",
    "<placeholder>", "placeholder", "xxx", "xxxx", "null", "none", "password", "pass",
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    for p in PLACEHOLDERS:
        if p in v and len(v) <= 24:
            return True
    return False

def validate_aws_access_key_id(ak: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", ak or ""))

def validate_aws_secret_access_key(sk: str) -> bool:
    if not sk or is_placeholder(sk):
        return False
    if len(sk) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sk))

def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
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
        return False
    except Exception:
        return False

def main():
    results = []

    found_any = False

    # AWS Access Key ID
    if AWS_ACCESS_KEY:
        found_any = True
        try:
            results.append("[VALID]" if validate_aws_access_key_id(AWS_ACCESS_KEY) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    # AWS Secret Access Key
    if AWS_SECRET_KEY:
        found_any = True
        try:
            results.append("[VALID]" if validate_aws_secret_access_key(AWS_SECRET_KEY) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    # OpenAI API Key (live validation)
    if OPENAI_API_KEY:
        found_any = True
        try:
            results.append("[VALID]" if validate_openai_key_live(OPENAI_API_KEY) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for the single overall failure
        print("[INVALID]")