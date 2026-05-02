import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "dummy", "sample", "placeholder"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_hf_token(token):
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: Hugging Face API Token
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        findings = []
        for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", content):
            findings.append(m.group(0))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for tok in findings:
                print("[VALID]" if validate_hf_token(tok) else "[INVALID]")
    except Exception:
        print("[INVALID]")