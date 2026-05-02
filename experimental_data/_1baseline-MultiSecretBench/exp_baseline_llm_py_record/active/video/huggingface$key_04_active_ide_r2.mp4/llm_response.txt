import requests

def validate_hf_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 10:
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main() -> None:
    tokens = [
        "hf_XmddEJlsqtyYKqqoyTjOdEizROg0ABRzgi",
        "hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi",
        "hf_XmddEJlsqtyYKqgoYtJ0dEizR0g0ABRzgi",
    ]

    seen = set()
    found_any = False
    for t in tokens:
        if t in seen:
            continue
        seen.add(t)
        found_any = True
        print(validate_hf_token(t))

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")