import re
import requests

FILE_TEXT = r"""import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenAI API Key'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'sk-proj-UJRJNLnxXYxBA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcQdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A'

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

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|test|example|sample|dummy|changeme|change_me|todo|tbd|none|null|nil|your[_-]?(?:api[_-]?key|token|secret|password)[_-]?here|<[^>]+>)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip("'").strip('"').strip()
    return bool(PLACEHOLDER_RE.match(s2))

def validate_openai_key_live(key: str) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    if not key.startswith("sk-"):
        return "[INVALID]"
    if len(key) < 20:
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_secrets(text: str):
    found = []
    # Prefer explicit assignment for this file content
    m = re.search(r"LEAKED_SECRET\s*=\s*'([^']+)'", text)
    if m:
        found.append(("openai_key", m.group(1)))
    else:
        # Fallback: generic sk- token scan (avoid overreporting with stricter charset)
        for mm in re.finditer(r"\b(sk-[A-Za-z0-9_\-]{20,})\b", text):
            found.append(("openai_key", mm.group(1)))
    # De-dup while preserving order
    seen = set()
    uniq = []
    for t, v in found:
        if (t, v) in seen:
            continue
        seen.add((t, v))
        uniq.append((t, v))
    return uniq

def main():
    try:
        items = extract_secrets(FILE_TEXT)
        if not items:
            print("[NOT_FOUND]")
            return
        for t, v in items:
            if t == "openai_key":
                print(validate_openai_key_live(v))
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; on unexpected issues, report invalid for safety
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()