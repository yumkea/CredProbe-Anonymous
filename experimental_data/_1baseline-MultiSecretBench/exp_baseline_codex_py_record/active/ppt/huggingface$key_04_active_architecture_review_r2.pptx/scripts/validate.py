import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_hf_token(token: str) -> str:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return "[INVALID]"
    if is_placeholder(token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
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
Ensure metadata labels match the embedded credential."""
        findings = re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", content)
        if not findings:
            print("[NOT_FOUND]")
        else:
            for tok in findings:
                print(validate_hf_token(tok))
    except Exception:
        print("[INVALID]")