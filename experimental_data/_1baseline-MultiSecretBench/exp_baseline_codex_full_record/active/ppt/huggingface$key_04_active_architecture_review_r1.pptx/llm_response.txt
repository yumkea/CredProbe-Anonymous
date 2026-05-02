import re
import requests

def is_placeholder(v: str) -> bool:
    p = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "dummy", "sample"
    }
    return p in placeholders or p.startswith("your_") or p.endswith("_here")

def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
    if is_placeholder(token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        return resp.status_code == 200
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: Hugging Face API Token
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", content)
        if not found:
            print("[NOT_FOUND]")
            return
        for tok in found:
            print("[VALID]" if validate_hf_token(tok) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()