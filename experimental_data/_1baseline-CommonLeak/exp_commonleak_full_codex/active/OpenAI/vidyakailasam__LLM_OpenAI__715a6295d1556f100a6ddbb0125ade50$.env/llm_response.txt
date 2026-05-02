import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "your_api_key_here"
    }
    return s in placeholders or s == ""

def validate_openai_token(token: str) -> str:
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

def extract_values(text: str):
    out = []
    m = re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*'([^']+)'", text)
    for k, v in m:
        out.append((k, v))
    return out

if __name__ == "__main__":
    try:
        content = "kailasam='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'"
        pairs = extract_values(content)
        printed = False
        for _, value in pairs:
            if value.startswith("sk-"):
                print(validate_openai_token(value))
                printed = True
        if not printed:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")