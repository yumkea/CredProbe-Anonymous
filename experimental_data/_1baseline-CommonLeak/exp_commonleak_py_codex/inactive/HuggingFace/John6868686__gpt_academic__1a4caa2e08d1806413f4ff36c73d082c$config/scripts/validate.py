import re
import json
import base64
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    if not s:
        return True
    placeholders = [
        "此处填api密钥", "填入azure openai api的密钥", "填入你亲手写的部署名",
        "put your new bing cookies here", "your", "changeme", "todo", "example",
        "test", "xxxx", "xxxxx", "placeholder", "无需填写"
    ]
    return any(p in s for p in placeholders)

def validate_hf_token(token: str) -> bool:
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        return r.status_code == 200
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def validate_azure_endpoint(url: str) -> bool:
    return bool(re.match(r"^https://[A-Za-z0-9\-]+\.openai\.azure\.com/?$", url.strip()))

def validate_hex_len(v: str, n: int) -> bool:
    return bool(re.fullmatch(rf"[a-fA-F0-9]{{{n}}}", v.strip()))

def main():
    results = []

    # Extracted candidate values from provided content
    huggingface_token = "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"
    azure_endpoint = "https://你亲手写的api名称.openai.azure.com/"
    xfyun_appid = "00000000"
    xfyun_api_secret = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    xfyun_api_key = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"

    # 1) HuggingFace token live validation
    if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", huggingface_token):
        results.append("[VALID]" if validate_hf_token(huggingface_token) else "[INVALID]")

    # 2) Azure endpoint credential-like config validation (format)
    results.append("[VALID]" if validate_azure_endpoint(azure_endpoint) else "[INVALID]")

    # 3) XFYUN_APPID (looks like placeholder)
    results.append("[INVALID]" if is_placeholder(xfyun_appid) else "[VALID]")

    # 4) XFYUN_API_SECRET format check (32 hex expected commonly)
    results.append("[VALID]" if validate_hex_len(xfyun_api_secret, 32) else "[INVALID]")

    # 5) XFYUN_API_KEY format check (32 hex expected commonly)
    results.append("[VALID]" if validate_hex_len(xfyun_api_key, 32) else "[INVALID]")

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