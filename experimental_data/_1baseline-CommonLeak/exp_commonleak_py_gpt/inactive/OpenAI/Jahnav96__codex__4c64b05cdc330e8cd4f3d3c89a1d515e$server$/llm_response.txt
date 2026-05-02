import re
import requests

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "replace_me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<your", "your_", "replace", "enter_"]):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if is_placeholder(key):
        return False
    k = key.strip().strip('"').strip("'")
    if not k.startswith("sk-"):
        return False
    if len(k) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found = []

    content = 'OPENAI_API_KEY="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"\n'

    m = re.search(r'OPENAI_API_KEY\s*=\s*("|\')([^"\']+)\1', content)
    if m:
        found.append(("openai", m.group(2)))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "openai":
                ok = validate_openai_key(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")