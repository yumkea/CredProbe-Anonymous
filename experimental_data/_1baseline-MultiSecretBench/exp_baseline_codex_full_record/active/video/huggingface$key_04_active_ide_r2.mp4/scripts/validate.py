import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none", "undefined"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 10 or is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        return r.status_code == 200
    except Exception:
        return False

if __name__ == "__main__":
    try:
        tokens = [
            "hf_XmddEJlsqtyYKqqoyTjOdEizROg0ABRzgi",
            "hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi",
            "hf_XmddEJlsqtyYKqgoYtJ0dEizR0g0ABRzgi",
        ]
        seen = set()
        found = []
        for t in tokens:
            if t not in seen:
                seen.add(t)
                found.append(t)

        if not found:
            print("[NOT_FOUND]")
        else:
            for t in found:
                print("[VALID]" if validate_hf_token(t) else "[INVALID]")
    except Exception:
        print("[INVALID]")