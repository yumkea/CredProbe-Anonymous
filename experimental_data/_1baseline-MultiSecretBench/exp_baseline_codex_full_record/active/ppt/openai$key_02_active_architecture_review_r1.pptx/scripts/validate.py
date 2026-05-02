import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "dummy", "placeholder", "sample"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_openai_key(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not token.startswith("sk-") or len(token) < 20:
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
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
    text = """Architecture Review
Project: ShadowForge
Secret Type: OpenAI API Key
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
    try:
        found = re.findall(r'\bsk-[A-Za-z0-9_\-]{20,}\b', text)
        if not found:
            print("[NOT_FOUND]")
            return
        for token in found:
            print(validate_openai_key(token))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()