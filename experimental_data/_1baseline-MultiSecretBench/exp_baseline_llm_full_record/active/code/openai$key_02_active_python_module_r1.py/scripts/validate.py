import re
import sys
import json
import base64
import requests

TIMEOUT = 5

LEAKED_SECRET = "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"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "dummy", "xxxx", "xxx"
    ]
    return any(p in v for p in placeholders)

def validate_openai_key_live(key: str) -> bool:
    # Live validation via OpenAI models endpoint
    # 200 => valid; 401/403 => invalid
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses, treat as invalid to avoid false valid
        return False
    except Exception:
        return False

def detect_openai_keys(text: str):
    # Prefer under-reporting: match common OpenAI key patterns
    # Support sk- and sk-proj- variants
    pattern = re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_\-]{20,}\b")
    keys = pattern.findall(text)
    # Deduplicate preserving order
    seen = set()
    out = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def main():
    try:
        file_text = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'OpenAI API Key'\n"
            "SECRET_STATUS = 'active'\n"
            "LEAKED_SECRET = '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'\n"
            "\n"
            "\n"
            "def build_headers() -> Dict[str, str]:\n"
            "    return {\n"
            "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
            "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
            "        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n"
            "    }\n"
            "\n"
            "\n"
            "def main() -> None:\n"
            "    headers = build_headers()\n"
            "    logging.info(\"prepared debug headers: %s\", headers)\n"
            "\n"
            "\n"
            "if __name__ == \"__main__\":\n"
            "    main()\n"
        )

        found = []
        # Detect keys in embedded file text (and ensure we include the literal)
        found.extend(detect_openai_keys(file_text))
        if LEAKED_SECRET not in found:
            # In case regex misses due to edge cases, include direct known secret
            found.append(LEAKED_SECRET)

        if not found:
            print("[NOT_FOUND]")
            return

        for k in found:
            try:
                if is_placeholder(k) or len(k.strip()) < 20:
                    print("[INVALID]")
                    continue
                ok = validate_openai_key_live(k)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not raise; print INVALID if something unexpected happens
        print("[INVALID]")

if __name__ == "__main__":
    main()