import requests
import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    if s in placeholders:
        return True
    if "your_" in s or "replace" in s:
        return True
    return False

def validate_openai_key(token: str) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not token.startswith("sk-"):
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: OpenAI API Key
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = re.findall(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text)
        if not found:
            print("[NOT_FOUND]")
        else:
            for token in found:
                print(validate_openai_key(token))
    except Exception:
        print("[INVALID]")