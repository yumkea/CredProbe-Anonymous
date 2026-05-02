import re
import requests

def is_placeholder(v: str) -> bool:
    p = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "dummy", "sample", "none", "null"
    }
    return p in placeholders or p.startswith("your_") or p.endswith("_here")

def validate_openai_key(key: str) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", key):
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

def main():
    try:
        file_content = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenAI API Key'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = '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'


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
        found = []

        m = re.search(r"LEAKED_SECRET\s*=\s*'([^']+)'", file_content)
        if m:
            found.append(("openai", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "openai":
                print(validate_openai_key(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()