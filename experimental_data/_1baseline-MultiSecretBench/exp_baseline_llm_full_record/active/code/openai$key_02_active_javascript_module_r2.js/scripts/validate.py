import re
import sys
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxxx", "xxx", "dummy"
    ]
    return v in placeholders or "replace_me" in v or "your_" in v and "key" in v

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str):
        return False
    if is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        content = r'''const secretType = "OpenAI API Key";
const secretStatus = "active";
const leakedSecret = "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";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
'''
        found = []

        # OpenAI token detection (sk-*)
        for m in re.finditer(r'(?<![A-Za-z0-9_])(?P<tok>sk-[A-Za-z0-9_\-]{10,})(?![A-Za-z0-9_\-])', content):
            tok = m.group("tok")
            found.append(("openai", tok))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        # Validate each found item, one label per item
        for kind, val in found:
            try:
                if kind == "openai":
                    ok = validate_openai_key(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")

    except Exception:
        # Must not raise; print INVALID to keep exit code 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()