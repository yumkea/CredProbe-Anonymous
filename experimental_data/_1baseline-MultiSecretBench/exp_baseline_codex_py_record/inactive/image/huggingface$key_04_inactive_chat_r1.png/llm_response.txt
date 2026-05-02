import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "sample", "inactive"
    }
    return s in placeholders

def validate_huggingface_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 10 or is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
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
    outputs = []
    try:
        token = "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"
        if validate_huggingface_token(token):
            outputs.append("[VALID]")
        else:
            outputs.append("[INVALID]")
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")