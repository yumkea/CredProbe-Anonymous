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
        "put your new bing cookies here", "your", "your_key_here", "changeme",
        "todo", "example", "test", "placeholder", "xxxx", "你亲手写的api名称"
    ]
    return any(p in s for p in placeholders)

def validate_hf_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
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

def validate_generic_secret(value: str) -> str:
    if is_placeholder(value):
        return "[INVALID]"
    return "[VALID]" if len(value.strip()) >= 8 else "[INVALID]"

def main():
    results = []

    # Detected likely secret in provided content
    hf_token = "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"
    results.append(validate_hf_token(hf_token))

    # Other key-like values present but clearly placeholders/examples
    api_key = "此处填API密钥"
    results.append(validate_generic_secret(api_key))

    azure_api_key = "填入azure openai api的密钥"
    results.append(validate_generic_secret(azure_api_key))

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