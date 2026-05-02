import requests

def is_placeholder(v):
    low = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "none", "null", "na", "n/a"
    }
    if low in placeholders:
        return True
    if "your_" in low or "placeholder" in low:
        return True
    return False

def validate_openai_key(token):
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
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
        findings = []
        openai_key = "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"
        findings.append(("openai", openai_key))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for t, v in findings:
                if t == "openai":
                    print("[VALID]" if validate_openai_key(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")