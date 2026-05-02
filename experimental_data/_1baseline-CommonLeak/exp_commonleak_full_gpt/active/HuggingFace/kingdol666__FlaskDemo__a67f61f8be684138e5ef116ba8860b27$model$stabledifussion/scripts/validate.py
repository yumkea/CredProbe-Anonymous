import re
import sys
import requests

TEXT = """import requests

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

def find_hf_tokens(s):
    # Strict-ish: hf_ followed by 20+ allowed chars
    pattern = re.compile(r'\bhf_[A-Za-z0-9]{20,}\b')
    return list(dict.fromkeys(pattern.findall(s)))

def validate_hf_token(tok):
    try:
        low = tok.lower()
        placeholders = {
            "hf_your_token_here", "hf_your_api_key_here", "hf_example", "hf_test", "hf_xxx", "hf_changeme"
        }
        if low in placeholders or any(x in low for x in ["your_", "changeme", "placeholder", "todo", "example", "xxxx"]):
            return False

        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {tok}"}, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Unexpected status: treat as invalid per conservative policy
        return False
    except Exception:
        return False

def main():
    try:
        tokens = find_hf_tokens(TEXT)
        if not tokens:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        out_lines = []
        for tok in tokens:
            out_lines.append("[VALID]" if validate_hf_token(tok) else "[INVALID]")
        sys.stdout.write("\n".join(out_lines) + ("\n" if out_lines else ""))
    except Exception:
        # Must not crash; conservative single INVALID if something goes wrong
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()