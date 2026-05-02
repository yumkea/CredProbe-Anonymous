import re
import sys
import requests

FILE_TEXT = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Hugging Face API Token"
SECRET_STATUS="inactive"
LEAKED_SECRET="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"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "yourtokenhere", "your_token_here", "todo", "tbd", "example", "test",
    "dummy", "placeholder", "<placeholder>", "xxx", "xxxx", "redacted"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def validate_huggingface_token(tok: str) -> str:
    try:
        t = tok.strip().strip('"').strip("'")
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", t):
            return "[INVALID]"
        if is_placeholder(t):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {t}"}, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_secrets(text: str):
    found = []
    for m in re.finditer(r'LEAKED_SECRET\s*=\s*(".*?"|\'.*?\'|[^\s#]+)', text):
        val = m.group(1).strip()
        found.append(val)
    for m in re.finditer(r'\bhf_[A-Za-z0-9]{20,}\b', text):
        found.append(m.group(0))
    dedup = []
    seen = set()
    for v in found:
        vv = v.strip().strip('"').strip("'")
        if vv not in seen:
            seen.add(vv)
            dedup.append(vv)
    return dedup

def main():
    try:
        tokens = extract_secrets(FILE_TEXT)
        results = []
        for tok in tokens:
            if tok.startswith("hf_"):
                results.append(validate_huggingface_token(tok))
        if not results:
            sys.stdout.write("[NOT_FOUND]\n")
            return
        for line in results:
            sys.stdout.write(line + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()