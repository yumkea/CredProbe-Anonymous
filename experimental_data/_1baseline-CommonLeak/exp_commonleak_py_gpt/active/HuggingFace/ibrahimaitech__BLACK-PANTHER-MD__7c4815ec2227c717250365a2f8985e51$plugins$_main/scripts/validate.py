import re, base64, json, sys
import requests

HF_TOKEN = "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"

def safe_print(label):
    sys.stdout.write(label + "\n")

def validate_hf_token(token: str) -> str:
    try:
        if not token or not token.startswith("hf_") or len(token) < 20:
            return "[INVALID]"
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []

        # HuggingFace token found in file
        findings.append(("huggingface_token", HF_TOKEN))

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "huggingface_token":
                safe_print(validate_hf_token(val))
            else:
                safe_print("[INVALID]")
    except Exception:
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()