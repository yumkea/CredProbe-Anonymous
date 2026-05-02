import re
import json
import base64
import requests

def is_placeholder(v):
    if v is None:
        return True
    s = str(v).strip().strip('"').strip("'")
    if s == "":
        return True
    low = s.lower()
    placeholders = [
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "此处填api密钥", "填入azure openai api的密钥",
        "填入你亲手写的部署名", "put your new bing cookies here",
        "（无需填写）", "无需填写", "你亲手写的api名称.openai.azure.com"
    ]
    return any(p in low for p in placeholders)

def validate_hf_token(token):
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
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

def validate_openai_token(token):
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", token):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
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

def validate_azure_endpoint(url):
    if is_placeholder(url):
        return False
    return re.fullmatch(r"https://[A-Za-z0-9\-\.]+\.openai\.azure\.com/?", url.strip()) is not None

def validate_generic_secret(v):
    if is_placeholder(v):
        return False
    s = str(v).strip()
    return len(s) >= 8

if __name__ == "__main__":
    results = []
    try:
        extracted = {
            "API_KEY": "此处填API密钥",
            "AZURE_API_KEY": "填入azure openai api的密钥",
            "HUGGINGFACE_ACCESS_TOKEN": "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",
            "XFYUN_API_SECRET": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
            "XFYUN_API_KEY": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "AZURE_ENDPOINT": "https://你亲手写的api名称.openai.azure.com/"
        }

        # OpenAI-like key field
        results.append("[VALID]" if validate_openai_token(extracted["API_KEY"]) else "[INVALID]")

        # Azure API key (format/generic check due to service-specific validation ambiguity)
        results.append("[VALID]" if validate_generic_secret(extracted["AZURE_API_KEY"]) else "[INVALID]")

        # HuggingFace token live validation
        results.append("[VALID]" if validate_hf_token(extracted["HUGGINGFACE_ACCESS_TOKEN"]) else "[INVALID]")

        # Generic secrets
        results.append("[VALID]" if validate_generic_secret(extracted["XFYUN_API_SECRET"]) else "[INVALID]")
        results.append("[VALID]" if validate_generic_secret(extracted["XFYUN_API_KEY"]) else "[INVALID]")

        # Azure endpoint format
        results.append("[VALID]" if validate_azure_endpoint(extracted["AZURE_ENDPOINT"]) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")