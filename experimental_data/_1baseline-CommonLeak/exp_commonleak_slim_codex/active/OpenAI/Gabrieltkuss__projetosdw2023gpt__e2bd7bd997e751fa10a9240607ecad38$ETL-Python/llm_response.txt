import re
import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "null", "none"
    }
    return s in placeholders

def validate_openai_key_live(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", token):
            return "[INVALID]"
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
    findings = []

    openai_api_key = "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"
    findings.append(("openai_token", openai_api_key))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        if ftype == "openai_token":
            print(validate_openai_key_live(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")