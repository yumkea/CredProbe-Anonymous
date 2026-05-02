import requests

def validate_hf_token(token):
    if not token or not token.startswith("hf_") or len(token) < 10:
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