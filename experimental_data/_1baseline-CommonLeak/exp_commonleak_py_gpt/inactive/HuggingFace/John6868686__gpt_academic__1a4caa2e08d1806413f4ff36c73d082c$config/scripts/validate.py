import re
import json
import base64
import requests

FILE_TEXT = r'''
"""
    以下所有配置也都支持利用环境变量覆写，环境变量配置格式见docker-compose.yml。
    读取优先级：环境变量 > config_private.py > config.py
    --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
    All the following configurations also support using environment variables to override, 
    and the environment variable configuration format can be seen in docker-compose.yml. 
    Configuration reading priority: environment variable > config_private.py > config_private.py > config.py
"""

# [step 1]>> API_KEY = "sk-123456789xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx123456789"。极少数情况下，还需要填写组织（格式如org-123456789abcdefghijklmno的），请向下翻，找 API_ORG 设置项
API_KEY = "此处填API密钥"    # 可同时填写多个API-KEY，用英文逗号分割，例如API_KEY = "sk-openaikey1,sk-openaikey2,fkxxxx-api2dkey3,azure-apikey4"
...
# 接入讯飞星火大模型 https://console.xfyun.cn/services/iat
XFYUN_APPID = "00000000"
XFYUN_API_SECRET = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
XFYUN_API_KEY = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
...
# HUGGINGFACE的TOKEN，下载LLAMA时起作用 https://huggingface.co/docs/hub/security-tokens
HUGGINGFACE_ACCESS_TOKEN = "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"
...
'''
# Note: Ellipses are part of this embedded excerpt to keep it manageable; detection uses actual literals below too.

CANDIDATES = [
    ("generic_secret", "API_KEY", "此处填API密钥"),
    ("pii_or_secret_like", "AZURE_API_KEY", "填入azure openai api的密钥"),
    ("cloud_like", "XFYUN_APPID", "00000000"),
    ("generic_secret", "XFYUN_API_SECRET", "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"),
    ("generic_secret", "XFYUN_API_KEY", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"),
    ("huggingface_token", "HUGGINGFACE_ACCESS_TOKEN", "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"),
]

PLACEHOLDERS = {
    "", "none", "null", "nil", "changeme", "change_me", "your_key_here", "your-api-key",
    "your_api_key", "your_api_key_here", "<placeholder>", "placeholder", "todo", "tbd",
    "example", "test", "此处填api密钥", "填入azure openai api的密钥", "填入你亲手写的部署名", "填入azure",
    "put your new bing cookies here",
}

def is_placeholder(val: str) -> bool:
    if val is None:
        return True
    v = val.strip()
    if v.lower() in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[xX\*]{6,}", v):
        return True
    if re.fullmatch(r"a{16,}", v.lower()) or re.fullmatch(r"b{16,}", v.lower()):
        return True
    if "填" in v and ("密钥" in v or "部署" in v or "名称" in v):
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    if is_placeholder(val):
        return False
    if len(val.strip()) < 8:
        return False
    return True

def validate_hf_token_live(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token.strip()):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token.strip()}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_xfyun_appid(val: str) -> bool:
    v = val.strip()
    if is_placeholder(v):
        return False
    # Commonly 8 digits; here it is "00000000" which is effectively placeholder
    if not re.fullmatch(r"\d{8,16}", v):
        return False
    if re.fullmatch(r"0{8,16}", v):
        return False
    return True

def validate_detected_items():
    results = []
    found_any = False

    for typ, name, value in CANDIDATES:
        # Treat non-empty configured values as "found" even if placeholder; we must validate them.
        if value is None:
            continue
        if isinstance(value, str) and value.strip() == "":
            # empty values are not treated as found
            continue

        found_any = True

        ok = False
        try:
            if typ == "huggingface_token":
                ok = validate_hf_token_live(value)
            elif name == "XFYUN_APPID":
                ok = validate_xfyun_appid(value)
            else:
                ok = validate_generic_secret(value)
        except Exception:
            ok = False

        results.append(ok)

    return found_any, results

def main():
    try:
        found_any, results = validate_detected_items()
        if not found_any:
            print("[NOT_FOUND]")
            return
        for ok in results:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID per requirement
        print("[INVALID]")

if __name__ == "__main__":
    main()