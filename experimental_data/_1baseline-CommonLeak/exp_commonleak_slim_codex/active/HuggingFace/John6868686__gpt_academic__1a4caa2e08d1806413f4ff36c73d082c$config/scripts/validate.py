import re
import json
import base64
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "xxxxx", "changeme", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "none", "null",
        "此处填api密钥", "填入azure openai api的密钥", "填入你亲手写的部署名"
    }
    if s in placeholders:
        return True
    if "put your" in s or "填入" in s or "此处填" in s:
        return True
    return False

def validate_hf_token(token):
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_generic_secret(val):
    if is_placeholder(val):
        return False
    return len((val or "").strip()) >= 8

def main():
    results = []

    # Extracted potential secrets from provided content
    xfyun_appid = "00000000"
    xfyun_api_secret = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    xfyun_api_key = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    hf_token = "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"

    # Validate detected items
    results.append("[VALID]" if validate_hf_token(hf_token) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(xfyun_appid) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(xfyun_api_secret) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(xfyun_api_key) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")