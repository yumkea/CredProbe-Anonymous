import re
import requests

def validate_openai_key(token):
    try:
        if not isinstance(token, str) or not token.strip():
            return "[INVALID]"
        t = token.strip()
        if not t.startswith("sk-") or len(t) < 20:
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

def main():
    labels = []
    seen = set()

    values = [
        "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",
        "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",
        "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",
        "2"
    ]

    for v in values:
        if v in seen:
            continue
        seen.add(v)
        if re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", v):
            labels.append(validate_openai_key(v))
        elif v == "2":
            labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for x in labels:
            print(x)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")