import requests

def validate_openai_key(token):
    try:
        if not token or not isinstance(token, str):
            return "[INVALID]"
        if not token.startswith("sk-"):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        found = []
        tokens = [
            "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",
            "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",
            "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",
            "2",
        ]
        unique_tokens = []
        seen = set()
        for t in tokens:
            if t not in seen:
                seen.add(t)
                unique_tokens.append(t)

        for t in unique_tokens:
            found.append(validate_openai_key(t))

        if not found:
            print("[NOT_FOUND]")
        else:
            for label in found:
                if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print(label)
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")