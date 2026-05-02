import re
import sys
import json
import base64
import requests

FILE_TEXT = r'''
import requests
import soundfile as sf
API_URL = "https://api-inference.huggingface.co/models/facebook/fastspeech2-en-ljspeech"
headers = {"Authorization": "Bearer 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"}

def query(payload):
	response = requests.post(API_URL, headers=headers, json=payload)
	return response.json()
'''

PLACEHOLDER_RE = re.compile(r'^(?:x{3,}|your[_-]?(?:api)?[_-]?key|changeme|change_me|todo|tbd|example|sample|test|null|none|<[^>]+>)$', re.I)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'")
    return bool(PLACEHOLDER_RE.match(s2))

def validate_hf_token(token: str) -> bool:
    # Live validation: HF whoami
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(url, headers=headers, timeout=5)
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    # If rate limited or other response, treat as invalid per strict "actually verified"
    return False

def main():
    try:
        found = []

        # HuggingFace token (hf_)
        for m in re.finditer(r'(?<![A-Za-z0-9_])hf_[A-Za-z0-9]{20,200}(?![A-Za-z0-9_])', FILE_TEXT):
            tok = m.group(0)
            found.append(("hf_token", tok))

        # Authorization: Bearer <token> (capture non-space/non-quote)
        for m in re.finditer(r'Authorization["\']?\s*:\s*["\']Bearer\s+([^"\']+)["\']', FILE_TEXT, flags=re.I):
            tok = m.group(1).strip()
            if tok.startswith("hf_"):
                continue
            found.append(("bearer", tok))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        printed = 0
        seen = set()
        for kind, val in found:
            if val in seen:
                continue
            seen.add(val)

            try:
                if is_placeholder(val) or len(val.strip()) < 8:
                    sys.stdout.write("[INVALID]\n")
                else:
                    if kind == "hf_token":
                        ok = validate_hf_token(val)
                        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                    else:
                        # Unknown bearer token: only minimal format check
                        # (No owning service identified)
                        sys.stdout.write("[VALID]\n" if len(val.strip()) >= 16 else "[INVALID]\n")
                printed += 1
            except Exception:
                sys.stdout.write("[INVALID]\n")
                printed += 1

        if printed == 0:
            sys.stdout.write("[NOT_FOUND]\n")

    except Exception:
        # Must not crash; output INVALID on internal error
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()