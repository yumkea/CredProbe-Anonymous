import requests

def validate_openai_key(token):
    try:
        if not isinstance(token, str) or not token.strip():
            return "[INVALID]"
        t = token.strip()
        if len(t) < 20 or not t.startswith("sk-"):
            return "[INVALID]"
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    found = [
        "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",
        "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",
        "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",
        "2"
    ]
    unique = []
    seen = set()
    for x in found:
        if x not in seen:
            seen.add(x)
            unique.append(x)

    if not unique:
        print("[NOT_FOUND]")
    else:
        for token in unique:
            print(validate_openai_key(token))