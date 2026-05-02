import requests

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    try:
        if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 20:
            return False
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    tokens = [
        "hf_XmddEJlsqtyYKqqoyTjOdEizROg0ABRzgi",
        "hf_XmddEJlsqtyYKqqoyTj0dEizR0g0ABRzgi",
        "hf_XmddEJlsqtyYKqgoYtJ0dEizR0g0ABRzgi",
        "hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi",
    ]

    seen = set()
    unique_tokens = []
    for t in tokens:
        if t not in seen:
            seen.add(t)
            unique_tokens.append(t)

    if not unique_tokens:
        print("[NOT_FOUND]")
        return

    for t in unique_tokens:
        ok = validate_hf_token(t)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")