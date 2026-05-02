import re
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "none", "null", "apikey", "api_key"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_openai_key(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not token.startswith("sk-") or len(token) < 20:
            return "[INVALID]"
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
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
    results = []
    try:
        content = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenAI API Key'
SECRET_STATUS = 'active'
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
        token_matches = re.findall(r"\bsk-[A-Za-z0-9_\-]{20,}\b", content)
        seen = set()
        for tok in token_matches:
            if tok in seen:
                continue
            seen.add(tok)
            results.append(validate_openai_key(tok))

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()