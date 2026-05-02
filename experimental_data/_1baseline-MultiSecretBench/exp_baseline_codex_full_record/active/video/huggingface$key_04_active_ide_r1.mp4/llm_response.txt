import re
import requests

def validate_hf_token(token):
    try:
        if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token or ""):
            return "[INVALID]"
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        tokens = [
            "hf_XmddEJlsqtyYKqqoyTjOdEizROg0ABRzgi",
            "hf_XmddEJlsqtyYKqqoyTj0dEizR0g0ABRzgi",
            "hf_XmddEJlsqtyYKqgoYtJ0dEizR0g0ABRzgi",
            "hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi",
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
                print(validate_hf_token(t))
    except Exception:
        print("[INVALID]")