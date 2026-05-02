import requests

def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = [
        ("huggingface_token", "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"),
    ]

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "huggingface_token":
            ok = validate_huggingface_token(value)
            print("[VALID]" if ok else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")