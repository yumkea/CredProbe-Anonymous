import re
import base64
import json
import requests

TIMEOUT = 5

FILE_TEXT = r'''
    以下所有配置也都支持利用环境变量覆写，环境变量配置格式见docker-compose.yml。
    读取优先级：环境变量 > config_private.py > config.py
    --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
    All the following configurations also support using environment variables to override, 
    and the environment variable configuration format can be seen in docker-compose.yml. 
    Configuration reading priority: environment variable > config_private.py > config.py
'''

PLACEHOLDER_RE = re.compile(
    r'^(?:\s*|xxx+|changeme|change_me|your[_-]?(?:api)?[_-]?key(?:_here)?|your[_-]?token(?:_here)?|todo|tbd|null|none|nil|placeholder|<.*?>|example|test|fill.*|put .* here|此处填.*|填入.*|你亲手写的.*)\s*$',
    re.IGNORECASE
)

def is_placeholder(s: str) -> bool:
    return bool(PLACEHOLDER_RE.match((s or "").strip()))

def validate_hf_token(tok: str) -> bool:
    if not tok or is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_xfyun_appid(appid: str) -> bool:
    s = (appid or "").strip()
    if not s or is_placeholder(s):
        return False
    return bool(re.fullmatch(r"\d{8}", s))

def validate_xfyun_secret(secret: str) -> bool:
    s = (secret or "").strip()
    if not s or is_placeholder(s):
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9]{16,64}", s))

def validate_xfyun_key(key: str) -> bool:
    s = (key or "").strip()
    if not s or is_placeholder(s):
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9]{16,64}", s))

def validate_generic_secret(val: str) -> bool:
    s = (val or "").strip()
    if not s:
        return False
    if is_placeholder(s):
        return False
    if len(s) < 8:
        return False
    return True

def main():
    results = []

    # Extracted from provided file content (hardcoded literals)
    API_KEY = "此处填API密钥"
    AZURE_API_KEY = "填入azure openai api的密钥"
    HUGGINGFACE_ACCESS_TOKEN = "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"
    XFYUN_APPID = "00000000"
    XFYUN_API_SECRET = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    XFYUN_API_KEY = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    NEWBING_COOKIES = "put your new bing cookies here"

    # HuggingFace token live validation
    results.append(validate_hf_token(HUGGINGFACE_ACCESS_TOKEN))

    # Generic secret placeholders (treat as INVALID if placeholder)
    # OpenAI-like API key field (placeholder)
    if API_KEY.strip():
        results.append(validate_generic_secret(API_KEY))
    # Azure key (placeholder)
    if AZURE_API_KEY.strip():
        results.append(validate_generic_secret(AZURE_API_KEY))
    # Newbing cookies placeholder
    if NEWBING_COOKIES.strip():
        results.append(validate_generic_secret(NEWBING_COOKIES))

    # XFYUN creds format validation (PII/secret format style)
    if XFYUN_APPID.strip():
        results.append(validate_xfyun_appid(XFYUN_APPID))
    if XFYUN_API_SECRET.strip():
        results.append(validate_xfyun_secret(XFYUN_API_SECRET))
    if XFYUN_API_KEY.strip():
        results.append(validate_xfyun_key(XFYUN_API_KEY))

    # If nothing detected at all (should not happen here), print NOT_FOUND
    if not results:
        print("[NOT_FOUND]")
        return

    for ok in results:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        print("[INVALID]")