import re
import sys
import requests

TIMEOUT = 5

TEXT = r"""import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenAI API Key'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'sk-proj-URJNlnxXYXbA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }

def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)

if __name__ == "__main__":
    main()
"""

def extract_openai_keys(s: str):
    # Conservative extraction: only sk- tokens with a reasonable charset/length
    pat = re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b")
    keys = pat.findall(s)
    # Deduplicate preserving order
    seen = set()
    out = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def validate_openai_key(key: str) -> bool:
    # Live validation by calling OpenAI models endpoint
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid (no extra output allowed)
        return False
    except Exception:
        return False

def main():
    try:
        keys = extract_openai_keys(TEXT)
        if not keys:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for k in keys:
            ok = validate_openai_key(k)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not raise; treat as invalid result for one detected item if any, else NOT_FOUND
        try:
            keys = extract_openai_keys(TEXT)
            if keys:
                for _ in keys:
                    sys.stdout.write("[INVALID]\n")
            else:
                sys.stdout.write("[NOT_FOUND]\n")
        except Exception:
            sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    main()