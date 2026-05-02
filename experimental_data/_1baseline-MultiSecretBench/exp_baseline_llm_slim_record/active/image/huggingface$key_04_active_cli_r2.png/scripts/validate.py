import re
import sys
import requests

FILE_TEXT = r"""user@devbox:~/project$p
python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=Hugging Face API Token
[debug] status=active
[debug] leaked_secret=hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""

def validate_hf_token(tok: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok or ""):
        return False
    if re.search(r"(changeme|your|example|sample|test|todo|xxx|placeholder)", tok, re.I):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=5,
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
        found = []

        # HuggingFace tokens
        for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", FILE_TEXT):
            found.append(("hf_token", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            try:
                if kind == "hf_token":
                    ok = validate_hf_token(value)
                else:
                    ok = False
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()