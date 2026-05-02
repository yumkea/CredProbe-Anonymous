import re
import requests

def validate_hf_token(token):
    if not token or not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return "[INVALID]"
    try:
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

def main():
    results = []
    try:
        content = """import requests

API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
headers = {"Authorization": "Bearer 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"}


def query(payload):
    response = requests.post(API_URL, headers=headers, json=payload)
    return response.content
"""
        tokens = re.findall(r'Bearer\\s+(hf_[A-Za-z0-9]+)', content)
        seen = set()
        for t in tokens:
            if t not in seen:
                seen.add(t)
                results.append(validate_hf_token(t))
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")