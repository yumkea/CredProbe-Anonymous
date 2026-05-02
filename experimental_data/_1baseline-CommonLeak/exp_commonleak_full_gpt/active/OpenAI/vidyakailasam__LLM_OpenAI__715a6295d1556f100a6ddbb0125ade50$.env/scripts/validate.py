import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip("'").strip('"').strip()
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "replace_me", "replace-me"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    if "your" in low and ("key" in low or "token" in low or "secret" in low):
        return True
    return False

def validate_openai_key(token: str) -> bool:
    t = token.strip()
    if is_placeholder(t):
        return False
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", t):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    outputs = []
    try:
        content = "kailasam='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'\n"
        m = re.search(r"(?m)^\s*kailasam\s*=\s*(['\"])(?P<val>.+?)\1\s*$", content)
        if m:
            token = m.group("val")
            outputs.append("[VALID]" if validate_openai_key(token) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        if not outputs:
            print("[INVALID]")
        else:
            for _ in outputs:
                print("[INVALID]")

if __name__ == "__main__":
    main()