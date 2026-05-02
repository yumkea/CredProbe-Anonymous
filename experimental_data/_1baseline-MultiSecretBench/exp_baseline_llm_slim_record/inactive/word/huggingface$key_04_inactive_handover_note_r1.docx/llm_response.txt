import re
import sys
import json
import base64
import requests

TOKEN = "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"

PLACEHOLDER_RE = re.compile(r"^(x{3,}|your[_-]?(api[_-]?key|token|secret|password)[_-]?here|changeme|change[_-]?me|todo|tbd|example|test|dummy|null|none|<placeholder>)$", re.I)

def is_placeholder(s: str) -> bool:
    return bool(PLACEHOLDER_RE.match(s.strip()))

def validate_huggingface_token(token: str, timeout: float = 5.0) -> str:
    if not token or is_placeholder(token) or not token.startswith("hf_") or len(token) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Any other response: treat as invalid to avoid false VALIDs
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False
    outputs = []

    # Detect HuggingFace token(s) in provided content (hardcoded extracted token)
    hf_tokens = []
    if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", TOKEN.strip()):
        hf_tokens.append(TOKEN.strip())

    for t in hf_tokens:
        found_any = True
        outputs.append(validate_huggingface_token(t))

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark invalid for the single detected item if any, else NOT_FOUND
        try:
            if TOKEN and TOKEN.strip():
                sys.stdout.write("[INVALID]\n")
            else:
                sys.stdout.write("[NOT_FOUND]\n")
        except Exception:
            pass
        sys.exit(0)