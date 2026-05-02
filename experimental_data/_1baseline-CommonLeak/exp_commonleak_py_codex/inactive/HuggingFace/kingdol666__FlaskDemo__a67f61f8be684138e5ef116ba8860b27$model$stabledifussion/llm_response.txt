import re
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    if s in placeholders:
        return True
    if "your_" in s or "replace" in s:
        return True
    return False

def validate_hf_token(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
            return "[INVALID]"
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    file_text = """import requests

API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
headers = {"Authorization": "Bearer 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"}


def query(payload):
    response = requests.post(API_URL, headers=headers, json=payload)
    return response.content
"""

    hf_tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", file_text))
    for t in hf_tokens:
        findings.append(validate_hf_token(t))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for x in findings:
            print(x)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")