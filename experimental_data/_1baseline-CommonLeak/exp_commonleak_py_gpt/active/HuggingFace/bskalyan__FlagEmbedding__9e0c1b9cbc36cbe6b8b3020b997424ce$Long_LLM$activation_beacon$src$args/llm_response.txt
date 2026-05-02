import re
import sys
import base64
import json

try:
    import requests
except Exception:
    requests = None


HF_TOKEN = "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"


def safe_print(label: str):
    sys.stdout.write(label + "\n")


def validate_hf_token(token: str) -> bool:
    if not isinstance(token, str):
        return False
    if not token.startswith("hf_"):
        return False
    if len(token) < 20:
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,200}", token):
        return False

    if requests is None:
        return False

    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            try:
                _ = r.json()
            except Exception:
                pass
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    found_any = False

    token = HF_TOKEN
    if token:
        found_any = True
        ok = validate_hf_token(token)
        safe_print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash the pipeline; treat as invalid findings if any would have been processed
        safe_print("[INVALID]")