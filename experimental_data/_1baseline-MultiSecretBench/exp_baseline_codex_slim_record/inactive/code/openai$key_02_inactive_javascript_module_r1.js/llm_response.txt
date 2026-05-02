import requests

def is_placeholder(v):
    if not v:
        return True
    low = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none"
    }
    if low in placeholders:
        return True
    for p in placeholders:
        if p in low:
            return True
    return False

def validate_openai_key(token):
    if not token.startswith("sk-") or len(token) < 20:
        return False
    if is_placeholder(token):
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

def main():
    findings = []
    leaked_secret = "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"

    if leaked_secret.startswith("sk-"):
        findings.append(("openai", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        try:
            if typ == "openai":
                print("[VALID]" if validate_openai_key(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")