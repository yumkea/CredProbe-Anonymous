import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "replace_me", "replace-me", "sample"
    ]
    return v in placeholders or any(p in v for p in ["your_key", "your token", "your_token"])

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str):
        return False
    k = key.strip()
    if is_placeholder(k):
        return False
    if not (k.startswith("sk-") and len(k) >= 20):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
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
    findings = []

    openai_key = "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"
    findings.append(("openai_api_key", openai_key))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        ok = False
        try:
            if kind == "openai_api_key":
                ok = validate_openai_key(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")