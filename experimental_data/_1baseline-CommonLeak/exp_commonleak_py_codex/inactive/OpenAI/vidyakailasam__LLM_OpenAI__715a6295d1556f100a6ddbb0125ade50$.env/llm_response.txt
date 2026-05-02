import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "your_api_key_here", "placeholder", "dummy", "none", "null"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_openai_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not token.startswith("sk-"):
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

def detect_values(text: str):
    found = []
    # direct quoted assignments like key='value'
    for m in re.finditer(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*'([^']+)'", text):
        k, v = m.group(1), m.group(2)
        if v.startswith("sk-"):
            found.append(("openai", v))
        elif any(x in k.lower() for x in ["token", "secret", "key", "password", "passwd", "pwd", "credential", "auth", "passphrase", "apikey", "api_key"]):
            found.append(("generic", v))
    # standalone OpenAI-like tokens
    for m in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text):
        tok = m.group(0)
        if ("openai", tok) not in found:
            found.append(("openai", tok))
    return found

def main():
    content = "kailasam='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'"
    try:
        items = detect_values(content)
        if not items:
            print("[NOT_FOUND]")
            return
        for typ, val in items:
            if typ == "openai":
                print(validate_openai_token(val))
            else:
                if is_placeholder(val) or len(val.strip()) < 8:
                    print("[INVALID]")
                else:
                    print("[VALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()