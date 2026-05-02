import base64
import json
import re
import sys
import requests

TIMEOUT = 5

CONTENT = """gpt_api_key = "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"
clp_int_api_key = "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"
streetview_api_key = "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"
"""

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "dummy", "sample"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("sk-") and "example" in v:
        return True
    return False

def safe_http_get(url, headers=None, auth=None, params=None):
    try:
        r = requests.get(url, headers=headers, auth=auth, params=params, timeout=TIMEOUT)
        return r.status_code
    except Exception:
        return None

def validate_openai_key(key: str) -> str:
    try:
        if is_placeholder(key):
            return "[INVALID]"
        if not key.startswith("sk-") or len(key) < 20:
            return "[INVALID]"
        code = safe_http_get("https://api.openai.com/v1/models", headers={"Authorization": "Bearer " + key})
        if code == 200:
            return "[VALID]"
        if code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_google_api_key(key: str) -> str:
    try:
        if is_placeholder(key):
            return "[INVALID]"
        if not key.startswith("AIza"):
            return "[INVALID]"
        # Prefer a lightweight live validation for API keys: Google API keys often respond with 400/403 if invalid/restricted.
        # Use Geocoding API endpoint as generic validation; do not leak key.
        code = safe_http_get(
            "https://maps.googleapis.com/maps/api/geocode/json",
            params={"address": "New+York", "key": key}
        )
        if code == 200:
            return "[VALID]"
        if code in (400, 401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_api_key(value: str, var_name: str) -> str:
    try:
        if is_placeholder(value):
            return "[INVALID]"
        v = value.strip()
        if len(v) < 8:
            return "[INVALID]"
        # If it looks like a hex token, accept format as VALID (no owning service to live-check).
        if re.fullmatch(r"[a-f0-9]{40}", v, re.IGNORECASE):
            return "[VALID]"
        # Other non-empty secret-like values: format-only validation.
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def extract_assignments(text: str):
    results = []
    for m in re.finditer(r'(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*("([^"\\]*(?:\\.[^"\\]*)*)"|\'([^\'\\]*(?:\\.[^\'\\]*)*)\')\s*$', text):
        name = m.group(1)
        val = m.group(3) if m.group(3) is not None else m.group(4)
        results.append((name, val))
    return results

def main():
    outputs = []
    try:
        assigns = extract_assignments(CONTENT)

        # Detect explicit known tokens/keys
        for name, val in assigns:
            if val is None:
                continue
            v = val.strip()

            if v.startswith("sk-"):
                outputs.append(validate_openai_key(v))
                continue

            if v.startswith("AIza"):
                outputs.append(validate_google_api_key(v))
                continue

            # Generic secret detection on variable names containing api_key/token/secret/key/password, etc.
            if re.search(r"(api[_-]?key|apikey|token|secret|key|password|passwd|pwd|passphrase|credential|auth)", name, re.IGNORECASE):
                outputs.append(validate_generic_api_key(v, name))
                continue

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    line = "[INVALID]"
                print(line)

    except Exception:
        # Must not crash; print INVALID per detected item if any, else NOT_FOUND
        try:
            if outputs:
                for _ in outputs:
                    print("[INVALID]")
            else:
                print("[NOT_FOUND]")
        except Exception:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()