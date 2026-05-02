import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_huggingface_token(token):
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: Hugging Face API Token
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        tokens = re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", content)
        if not tokens:
            print("[NOT_FOUND]")
        else:
            for t in tokens:
                print("[VALID]" if validate_huggingface_token(t) else "[INVALID]")
    except Exception:
        print("[INVALID]")