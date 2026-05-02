import re
import requests

OPENAI_KEY = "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"

PLACEHOLDER_RE = re.compile(r"^(?:x+|your[_-]?(?:api)?[_-]?key[_-]?here|changeme|change_me|todo|tbd|placeholder|example|test|null|none|nil)$", re.I)

def is_placeholder(s: str) -> bool:
    if not s:
        return True
    t = s.strip().strip('"').strip("'").strip()
    if PLACEHOLDER_RE.match(t):
        return True
    if "<" in t and ">" in t:
        # likely <token> style placeholder
        return True
    return False

def validate_openai_key_live(key: str) -> bool:
    # Live validation: GET /v1/models
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid (cannot verify as usable)
        return False
    except Exception:
        return False

def main():
    results = []
    try:
        key = OPENAI_KEY.strip()
        # Detect: OpenAI key style (sk- / sk-proj-)
        if key.startswith("sk-") and len(key) >= 20:
            if is_placeholder(key):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_openai_key_live(key) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for line in results:
                print(line)
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()