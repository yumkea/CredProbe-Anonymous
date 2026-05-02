import re
import requests

FILE_TEXT = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Hugging Face API Token"
SECRET_STATUS="active"
LEAKED_SECRET="hf_XmddEJlsqtyYKqqoyTj0dEizR0gOABRzgi"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "test", "dummy", "placeholder", "<placeholder>",
        "xxx", "xxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def find_hf_tokens(text: str):
    # Prefer explicit leaked secret assignment, then fallback to token pattern search.
    tokens = []
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
    if m:
        tokens.append(m.group(1).strip())
    for t in re.findall(r'\bhf_[A-Za-z0-9]{20,}\b', text):
        if t not in tokens:
            tokens.append(t)
    return tokens

def validate_hf_token(token: str) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        # Other responses: treat as invalid for usability check
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    outputs = []
    hf_tokens = find_hf_tokens(FILE_TEXT)

    for tok in hf_tokens:
        outputs.append(validate_hf_token(tok))

    if not outputs:
        print("[NOT_FOUND]")
        return
    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead of raising.
        print("[INVALID]")