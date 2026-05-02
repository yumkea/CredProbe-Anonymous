import re
import sys
import json
import base64
import requests

FILE_TEXT = """user@devbox:~/project$p
python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=Hugging Face API Token
[debug] status=active
[debug] leaked_secret=hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""

PLACEHOLDER_RE = re.compile(r"^(?:x{3,}|changeme|change_me|your[_-]?(?:api[_-]?key|key|token|secret|password)|todo|example|test|dummy|null|none|<placeholder>)$",
                            re.IGNORECASE)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'")
    return bool(PLACEHOLDER_RE.match(s2))

def validate_hf_token(tok: str) -> str:
    try:
        t = tok.strip()
        if not t.startswith("hf_") or len(t) < 20 or is_placeholder(t):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {t}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_hf_tokens(text: str):
    # HuggingFace tokens typically: hf_ + [A-Za-z0-9]{30,}
    # Use conservative matching to reduce false positives.
    return list(dict.fromkeys(re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", text)))

def main():
    try:
        results = []
        hf_tokens = extract_hf_tokens(FILE_TEXT)

        for tok in hf_tokens:
            results.append(validate_hf_token(tok))

        if not results:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(results) + "\n")
    except Exception:
        # Must not crash; treat as invalid finding set.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()