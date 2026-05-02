import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key", "your token", "token", "api_key"
    }
    return s in placeholders or s.startswith("your_")

def validate_hf_token(token: str) -> str:
    try:
        if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token or ""):
            return "[INVALID]"
        if is_placeholder(token):
            return "[INVALID]"
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []
    content = """headers = {"Authorization": f"Bearer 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"}"""
    hf_tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{30,}\b", content))
    for t in hf_tokens:
        findings.append(validate_hf_token(t))
    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")