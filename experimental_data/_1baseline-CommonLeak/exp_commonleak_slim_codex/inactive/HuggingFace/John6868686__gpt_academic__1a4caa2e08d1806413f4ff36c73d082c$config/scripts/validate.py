import re
import json
import base64
import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    if s == "":
        return True
    placeholders = [
        "此处填api密钥", "填入azure openai api的密钥", "填入你亲手写的部署名",
        "put your new bing cookies here", "your", "changeme", "todo", "example",
        "test", "placeholder", "xxxxx", "xxxx", "你亲手写的api名称"
    ]
    return any(p in s for p in placeholders)

def validate_hf_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(v: str, min_len: int = 8) -> str:
    if is_placeholder(v):
        return "[INVALID]"
    return "[VALID]" if len(v.strip()) >= min_len else "[INVALID]"

def main():
    results = []

    huggingface_access_token = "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"
    xfyun_api_secret = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    xfyun_api_key = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"

    results.append(validate_hf_token(huggingface_access_token))
    results.append(validate_generic_secret(xfyun_api_secret, 16))
    results.append(validate_generic_secret(xfyun_api_key, 16))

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