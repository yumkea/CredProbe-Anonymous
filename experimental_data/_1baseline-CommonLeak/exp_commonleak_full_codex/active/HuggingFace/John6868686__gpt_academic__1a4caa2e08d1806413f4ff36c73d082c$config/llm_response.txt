import re
import json
import base64
import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = [
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "此处填api密钥", "填入azure openai api的密钥", "填入你亲手写的部署名",
        "put your new bing cookies here"
    ]
    if s in placeholders:
        return True
    if "你的" in v or "填入" in v or "此处" in v:
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        return r.status_code == 200
    except Exception:
        return False

def validate_generic_secret(v: str) -> bool:
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def main():
    results = []

    candidates = [
        ("API_KEY", "此处填API密钥"),
        ("AZURE_API_KEY", "填入azure openai api的密钥"),
        ("XFYUN_API_SECRET", "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"),
        ("XFYUN_API_KEY", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"),
        ("HUGGINGFACE_ACCESS_TOKEN", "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"),
    ]

    found_any = False

    for name, value in candidates:
        if value is None or value == "":
            continue
        found_any = True

        if name == "HUGGINGFACE_ACCESS_TOKEN":
            results.append("[VALID]" if validate_hf_token(value) else "[INVALID]")
        elif "KEY" in name or "SECRET" in name or "TOKEN" in name:
            results.append("[VALID]" if validate_generic_secret(value) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")