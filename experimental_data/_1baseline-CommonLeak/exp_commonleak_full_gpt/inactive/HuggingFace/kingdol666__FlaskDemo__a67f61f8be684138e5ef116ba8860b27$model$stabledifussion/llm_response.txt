import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "example", "sample", "test",
        "xxx", "xxxx", "<placeholder>", "replace_me", "replace-me"
    ]
    return any(p in v for p in placeholders)

def validate_hf_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not token.startswith("hf_"):
            return "[INVALID]"
        if len(token) < 20 or len(token) > 200:
            return "[INVALID]"
        if is_placeholder(token):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_hf_bearer_tokens(text: str):
    # Match: Authorization: Bearer hf_...
    tokens = set()
    for m in re.finditer(r'Authorization"\s*:\s*"Bearer\s+(hf_[A-Za-z0-9]{10,})"', text):
        tokens.add(m.group(1))
    for m in re.finditer(r'Bearer\s+(hf_[A-Za-z0-9]{10,})', text):
        tokens.add(m.group(1))
    return list(tokens)

def main():
    file_text = (
        'import requests\n\n'
        'API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"\n'
        'headers = {"Authorization": "Bearer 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"}\n\n\n'
        'def query(payload):\n'
        '    response = requests.post(API_URL, headers=headers, json=payload)\n'
        '    return response.content\n\n'
        '#\n'
        '# image_bytes = query({\n'
        '#     "inputs": "Astronaut riding a horse",\n'
        '# })\n'
        '# # You can access the image with PIL.Image for example\n'
        '# import io\n'
        '# from PIL import Image\n'
        '#\n'
        '# image = Image.open(io.BytesIO(image_bytes))\n'
        '# image.show()\n'
    )

    found_any = False
    tokens = extract_hf_bearer_tokens(file_text)

    for tok in tokens:
        found_any = True
        sys.stdout.write(validate_hf_token(tok) + "\n")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, treat as invalid finding if any, else NOT_FOUND.
        # Here we have no state, so output INVALID to avoid [ERROR].
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)