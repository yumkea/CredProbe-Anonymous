import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token", "your_token", "todo", "tbd", "example", "test", "xxx",
        "<placeholder>", "placeholder", "replace_me", "replace-me", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "placeholder" in v or "your_" in v or "replace" in v:
        return True
    return False

def validate_huggingface_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    file_text = r'''const secretType = "Hugging Face API Token";
const secretStatus = "inactive";
const leakedSecret = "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";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
'''

    m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', file_text)
    if m:
        token = m.group(1).strip()
        found.append(("huggingface_token", token))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        if kind == "huggingface_token":
            sys.stdout.write(validate_huggingface_token(val) + "\n")
        else:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")