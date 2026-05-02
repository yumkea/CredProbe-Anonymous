import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null", "undefined"
    }
    return s in placeholders or s == ""

def validate_hf_token(token: str) -> str:
    t = token.strip().strip('"').strip("'")
    if is_placeholder(t):
        return "[INVALID]"
    if not t.startswith("hf_") or len(t) < 10:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []
        leaked_secret = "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"
        findings.append(validate_hf_token(leaked_secret))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(f)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()