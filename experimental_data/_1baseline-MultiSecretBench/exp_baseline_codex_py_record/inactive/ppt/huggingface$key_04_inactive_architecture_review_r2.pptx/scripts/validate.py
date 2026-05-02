import re
import requests

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "your_api_key_here", "<placeholder>", "placeholder", "dummy"
    }
    return low in placeholders or "your_" in low or "example" in low

def validate_hf_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token):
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
                print(validate_hf_token(tok))
    except Exception:
        print("[INVALID]")