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
"""

# [step 1]>> API_KEY = "sk-123456789xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx123456789"。极少数情况下，还需要填写组织（格式如org-123456789abcdefghijklmno的），请向下翻，找 API_ORG 设置项
API_KEY = "此处填API密钥"    # 可同时填写多个API-KEY，用英文逗号分割，例如API_KEY = "sk-openaikey1,sk-openaikey2,fkxxxx-api2dkey3,azure-apikey4"


# [step 2]>> 改为True应用代理，如果直接在海外服务器部署，此处不修改；如果使用本地或无地域限制的大模型时，此处也不需要修改
USE_PROXY = False
if USE_PROXY:
    """
    填写格式是 [协议]://  [地址] :[端口]，填写之前不要忘记把USE_PROXY改成True，如果直接在海外服务器部署，此处不修改
            <配置教程&视频教程> https://github.com/binary-husky/gpt_academic/issues/1>
    [协议] 常见协议无非socks5h/http; 例如 v2**y 和 ss* 的默认本地协议是socks5h; 而cl**h 的默认本地协议是http
    [地址] 懂的都懂，不懂就填localhost或者127.0.0.1肯定错不了（localhost意思是代理软件安装在本机上）
    [端口] 在代理软件的设置里找。虽然不同的代理软件界面不一样，但端口号都应该在最显眼的位置上
    """
    # 代理网络的地址，打开你的*学*网软件查看代理的协议(socks5h / http)、地址(localhost)和端口(11284)
    proxies = {
        #          [协议]://  [地址]  :[端口]
        "http":  "socks5h://localhost:11284",  # 再例如  "http":  "http://127.0.0.1:7890",
        "https": "socks5h://localhost:11284",  # 再例如  "https": "http://127.0.0.1:7890",
    }
else:
    proxies = None

AZURE_ENDPOINT = "https://你亲手写的api名称.openai.azure.com/"
AZURE_API_KEY = "填入azure openai api的密钥"    # 建议直接在API_KEY处填写，该选项即将被弃用
AZURE_ENGINE = "填入你亲手写的部署名"            # 读 docs\use_azure.md

NEWBING_COOKIES = """
put your new bing cookies here
"""

ALIYUN_TOKEN=""     # 例如 f37f30e0f9934c34a992f6f64f7eba4f
ALIYUN_APPKEY=""    # 例如 RoPlZrM88DnAFkZK
ALIYUN_ACCESSKEY="" # （无需填写）
ALIYUN_SECRET=""    # （无需填写）

XFYUN_APPID = "00000000"
XFYUN_API_SECRET = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
XFYUN_API_KEY = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"

HUGGINGFACE_ACCESS_TOKEN = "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"
'''

PLACEHOLDER_PAT = re.compile(
    r'^(?:\s*|'
    r'此处填API密钥|填入.*密钥|填入.*部署名|你亲手写的api名称|'
    r'put your .* here|your[_\-\s]*key.*|your[_\-\s]*token.*|'
    r'changeme|change_me|todo|tbd|example|test|xxx|xxxx+|'
    r'<.*?>'
    r')\s*$',
    re.IGNORECASE
)

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    return bool(PLACEHOLDER_PAT.match(s.strip()))

def safe_b64decode(s: str) -> bool:
    try:
        pad = '=' * (-len(s) % 4)
        base64.b64decode(s + pad, validate=True)
        return True
    except Exception:
        return False

def validate_hf_token(token: str) -> str:
    if is_placeholder(token) or not token.startswith("hf_") or len(token) < 10:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value: str) -> str:
    v = (value or "").strip()
    if is_placeholder(v):
        return "[INVALID]"
    if len(v) >= 8:
        return "[VALID]"
    return "[INVALID]"

def validate_xfyun_appid(appid: str) -> str:
    a = (appid or "").strip()
    if is_placeholder(a):
        return "[INVALID]"
    if re.fullmatch(r"\d{8}", a):
        return "[VALID]"
    return "[INVALID]"

def validate_xfyun_keylike(s: str) -> str:
    v = (s or "").strip()
    if is_placeholder(v):
        return "[INVALID]"
    if re.fullmatch(r"[A-Za-z0-9]{16,64}", v):
        return "[VALID]"
    return "[INVALID]"

def extract_string_assignments(text: str):
    # captures NAME = "value" or 'value'
    pattern = re.compile(r'^\s*([A-Z0-9_]+)\s*=\s*(?P<q>["\'])(.*?)\2\s*$', re.MULTILINE)
    out = []
    for m in pattern.finditer(text):
        out.append((m.group(1), m.group(3)))
    return out

def main():
    results = []

    assigns = extract_string_assignments(FILE_TEXT)
    kv = {k: v for (k, v) in assigns}

    # HuggingFace token
    if "HUGGINGFACE_ACCESS_TOKEN" in kv:
        results.append(validate_hf_token(kv["HUGGINGFACE_ACCESS_TOKEN"]))

    # XFYUN credentials (format checks)
    if "XFYUN_APPID" in kv:
        results.append(validate_xfyun_appid(kv["XFYUN_APPID"]))
    if "XFYUN_API_SECRET" in kv:
        results.append(validate_xfyun_keylike(kv["XFYUN_API_SECRET"]))
    if "XFYUN_API_KEY" in kv:
        results.append(validate_xfyun_keylike(kv["XFYUN_API_KEY"]))

    # Generic secret-like variables with placeholders
    for name in ("API_KEY", "AZURE_API_KEY", "AZURE_ENGINE", "AZURE_ENDPOINT", "NEWBING_COOKIES", "ALIYUN_TOKEN", "ALIYUN_APPKEY"):
        if name in kv:
            results.append(validate_generic_secret(kv[name]))

    # Also scan for explicit token patterns in the text (under-reporting: only strong signals)
    found_any = False
    for m in re.finditer(r'(?<![A-Za-z0-9_])(hf_[A-Za-z0-9]{10,})(?![A-Za-z0-9_])', FILE_TEXT):
        found_any = True
        results.append(validate_hf_token(m.group(1)))

    # De-duplicate while preserving order
    dedup = []
    seen = set()
    for r in results:
        if r not in ("[VALID]", "[INVALID]"):
            continue
        key = (r, len(dedup))
        dedup.append(r)

    if not results and not found_any:
        print("[NOT_FOUND]")
        return

    if not results:
        print("[NOT_FOUND]")
        return

    for line in results:
        if line in ("[VALID]", "[INVALID]"):
            print(line)
    if all(line not in ("[VALID]", "[INVALID]") for line in results):
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")