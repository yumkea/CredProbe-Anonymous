import re
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none"
    }
    return s in placeholders or "your_" in s and "_here" in s

def validate_hf_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    file_text = """import requests

API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
headers = {"Authorization": "Bearer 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"}


def query(payload):
    response = requests.post(API_URL, headers=headers, json=payload)
    return response.content

#
# image_bytes = query({
#     "inputs": "Astronaut riding a horse",
# })
# # You can access the image with PIL.Image for example
# import io
# from PIL import Image
#
# image = Image.open(io.BytesIO(image_bytes))
# image.show()
"""

    bearer_tokens = re.findall(r'Authorization"\s*:\s*"Bearer\s+([^"]+)"', file_text)
    hf_tokens = re.findall(r'\bhf_[A-Za-z0-9]{20,}\b', file_text)

    used = set()
    for t in bearer_tokens:
        if t.startswith("hf_"):
            findings.append(validate_hf_token(t))
            used.add(t)

    for t in hf_tokens:
        if t not in used:
            findings.append(validate_hf_token(t))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")