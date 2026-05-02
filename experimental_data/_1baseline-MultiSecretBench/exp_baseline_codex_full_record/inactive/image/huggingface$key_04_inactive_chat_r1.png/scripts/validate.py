import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", "n/a"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_huggingface_token(token: str) -> str:
    if not token or not token.startswith("hf_") or len(token) < 10:
        return "[INVALID]"
    if is_placeholder(token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            ("huggingface_token", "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"),
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "huggingface_token":
                    print(validate_huggingface_token(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")