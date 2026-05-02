import re
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test", "dummy",
        "replace_me", "replace-me", "password", "pass", "secret", "token"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "placeholder", "example", "dummy"]):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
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
        # Other statuses (e.g., 429, 5xx) are treated as invalid for this audit validation
        return False
    except Exception:
        return False

def extract_candidates(text: str):
    cands = []
    # OpenAI keys: sk-... (allow typical chars seen in keys)
    for m in re.finditer(r'\bsk-[A-Za-z0-9_\-]{20,}\b', text):
        cands.append(("openai_key", m.group(0)))
    # Authorization: Bearer tokens
    for m in re.finditer(r'Authorization\s*:\s*Bearer\s+([A-Za-z0-9\-\._~\+\/]+=*)', text, flags=re.IGNORECASE):
        cands.append(("bearer_token", m.group(1)))
    # Generic secret assignments: key/token/secret/password in JS-ish text
    for m in re.finditer(
        r'(?i)\b(?:password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\b\s*[:=]\s*["\']([^"\']{8,})["\']',
        text
    ):
        cands.append(("generic_secret", m.group(1)))
    return cands

def validate_generic_secret(val: str) -> bool:
    if not val or len(val.strip()) < 8:
        return False
    if is_placeholder(val):
        return False
    return True

def main():
    try:
        file_text = """const secretType = "OpenAI API Key";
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
"""
        candidates = extract_candidates(file_text)

        # Additionally, extract explicit leakedSecret assignment value if present
        m = re.search(r'\bleakedSecret\s*=\s*"([^"]+)"', file_text)
        if m:
            candidates.append(("openai_key", m.group(1)))

        # Deduplicate while preserving order
        seen = set()
        uniq = []
        for t, v in candidates:
            key = (t, v)
            if key not in seen:
                seen.add(key)
                uniq.append((t, v))

        if not uniq:
            print("[NOT_FOUND]")
            return

        for typ, val in uniq:
            ok = False
            try:
                if typ == "openai_key":
                    ok = validate_openai_key(val)
                elif typ == "generic_secret":
                    ok = validate_generic_secret(val)
                elif typ == "bearer_token":
                    # If it looks like OpenAI key, validate; else format-check only
                    if val.startswith("sk-"):
                        ok = validate_openai_key(val)
                    else:
                        ok = validate_generic_secret(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; if anything unexpected occurs, conservatively output INVALID once
        print("[INVALID]")

if __name__ == "__main__":
    main()