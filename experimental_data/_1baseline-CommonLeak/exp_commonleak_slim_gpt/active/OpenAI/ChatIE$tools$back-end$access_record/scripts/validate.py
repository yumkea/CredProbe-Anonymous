import requests

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    try:
        if not (isinstance(key, str) and key.startswith("sk-") and len(key) >= 20):
            return False
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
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
    try:
        candidates = [
            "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",
            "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",
            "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",
        ]

        seen = set()
        keys = []
        for k in candidates:
            if k not in seen:
                seen.add(k)
                keys.append(k)

        if not keys:
            print("[NOT_FOUND]")
            return

        for k in keys:
            print("[VALID]" if validate_openai_key(k) else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()