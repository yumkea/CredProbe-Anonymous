import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip()
    if v == "":
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your api", "your_api", "yourapikey",
        "your_token", "yourtoken", "todo", "tbd", "xxx", "xxxx", "example",
        "placeholder", "<placeholder>", "fill", "填入", "此处填", "put your", "这里填写",
        "你亲手写的", "密钥", "api密钥", "api key", "api-key",
    ]
    for p in placeholders:
        if p in low:
            return True
    if re.fullmatch(r"[xX\*]{6,}", v):
        return True
    return False

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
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

def validate_generic_secret(value: str) -> bool:
    if not value or is_placeholder(value):
        return False
    if len(value.strip()) < 8:
        return False
    return True

def main():
    found_any = False
    outputs = []

    # Extracted values from provided file content (hardcoded, no file I/O)
    API_KEY = "此处填API密钥"
    AZURE_API_KEY = "填入azure openai api的密钥"
    NEWBING_COOKIES = "put your new bing cookies here"
    HUGGINGFACE_ACCESS_TOKEN = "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"
    XFYUN_API_SECRET = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    XFYUN_API_KEY = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    XFYUN_APPID = "00000000"

    # HUGGINGFACE token (live validation)
    if HUGGINGFACE_ACCESS_TOKEN:
        found_any = True
        try:
            outputs.append("[VALID]" if validate_hf_token(HUGGINGFACE_ACCESS_TOKEN) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    # Generic secrets (format/placeholder validation only)
    generic_candidates = [
        ("API_KEY", API_KEY),
        ("AZURE_API_KEY", AZURE_API_KEY),
        ("NEWBING_COOKIES", NEWBING_COOKIES),
        ("XFYUN_API_SECRET", XFYUN_API_SECRET),
        ("XFYUN_API_KEY", XFYUN_API_KEY),
    ]
    for _, val in generic_candidates:
        if val is None:
            continue
        v = str(val)
        if v.strip() == "":
            continue
        found_any = True
        try:
            outputs.append("[VALID]" if validate_generic_secret(v) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    # PII detection in this file: none confidently present -> do nothing

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        if line in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            print(line)
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        print("[INVALID]")