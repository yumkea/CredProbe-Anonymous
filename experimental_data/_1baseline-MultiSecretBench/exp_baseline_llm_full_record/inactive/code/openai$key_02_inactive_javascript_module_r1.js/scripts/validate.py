import re
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "example", "sample", "test", "xxx", "<placeholder>", "replace_me", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v or ""):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str):
        return False
    if is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    try:
        resp = requests.get(url, headers={"Authorization": f"Bearer {key}"}, timeout=5)
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    # OpenAI keys can include letters/digits/underscore/hyphen; keep conservative boundaries.
    pattern = re.compile(r'(?<![A-Za-z0-9_/-])(sk-[A-Za-z0-9_\-]{16,})(?![A-Za-z0-9_\-])')
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    file_text = r'''const secretType = "OpenAI API Key";
const secretStatus = "inactive";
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
    found_any = False
    results = []

    try:
        keys = extract_openai_keys(file_text)
        if keys:
            found_any = True
            for k in keys:
                results.append("[VALID]" if validate_openai_key(k) else "[INVALID]")
    except Exception:
        # Must not crash; if detection/validation fails unexpectedly, treat as invalid for a detected item
        if found_any:
            results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0 without printing [ERROR]
        print("[INVALID]")