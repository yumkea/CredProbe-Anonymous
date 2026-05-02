import re
import requests

FILE_TEXT = """Quarterly Report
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

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "your token", "your_token", "todo", "tbd", "xxx", "example", "sample",
        "<placeholder>", "placeholder", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    if v.strip("<>") in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_hf_token(token: str) -> str:
    try:
        if not token.startswith("hf_") or len(token) < 20 or is_placeholder(token):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_hf_tokens(text: str):
    tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{10,}\b", text))
    return sorted(tokens)

def main():
    try:
        found = []
        hf_tokens = extract_hf_tokens(FILE_TEXT)
        for t in hf_tokens:
            found.append(validate_hf_token(t))

        if not found:
            print("[NOT_FOUND]")
        else:
            for line in found:
                print(line)
    except Exception:
        # Must not raise; safest fallback
        print("[INVALID]")

if __name__ == "__main__":
    main()