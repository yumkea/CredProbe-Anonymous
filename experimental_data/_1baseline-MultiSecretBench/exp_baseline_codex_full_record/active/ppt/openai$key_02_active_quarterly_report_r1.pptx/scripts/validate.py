import requests

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders

def validate_openai_key(key):
    if not key or is_placeholder(key):
        return False
    if not (key.startswith("sk-") and len(key) >= 20):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("openai", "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")
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for typ, val in findings:
                if typ == "openai":
                    print("[VALID]" if validate_openai_key(val) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")