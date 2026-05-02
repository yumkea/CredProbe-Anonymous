import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    if not v:
        return True
    if any(p in v for p in placeholders):
        return True
    if v in {"null", "none", "nil"}:
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,300}", key.strip()):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key.strip()}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_secrets(text: str):
    found = []
    for m in re.finditer(r"(?i)\bsk-[A-Za-z0-9_\-]{20,300}\b", text):
        found.append(("openai", m.group(0)))
    return found

def main():
    try:
        file_text = "kailasam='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'\n"
        items = extract_secrets(file_text)

        if not items:
            print("[NOT_FOUND]")
            return

        for typ, val in items:
            ok = False
            if typ == "openai":
                ok = validate_openai_key(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()