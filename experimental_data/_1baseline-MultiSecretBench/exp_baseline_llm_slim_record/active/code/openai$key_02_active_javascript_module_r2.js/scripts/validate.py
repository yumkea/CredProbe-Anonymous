import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "fixme", "example", "sample", "test", "dummy", "placeholder",
        "<placeholder>", "xxx", "xxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_secrets(text: str):
    findings = []

    # OpenAI keys: sk-...
    for m in re.finditer(r'(?<![A-Za-z0-9_])sk-[A-Za-z0-9_\-]{20,}(?![A-Za-z0-9_\-])', text):
        findings.append(("openai_key", m.group(0)))

    # Authorization: Bearer ...
    for m in re.finditer(r'Authorization\s*:\s*Bearer\s+([A-Za-z0-9\-\._~\+\/]+=*)', text, flags=re.IGNORECASE):
        tok = m.group(1)
        if len(tok) >= 16:
            findings.append(("bearer_token", tok))

    # JWT eyJ...
    for m in re.finditer(r'(?<![A-Za-z0-9_-])(eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,})(?![A-Za-z0-9_-])', text):
        findings.append(("jwt", m.group(1)))

    # Generic secret variables: password|token|secret|key ... = "value"
    for m in re.finditer(r'(?i)\b(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\b\s*[:=]\s*["\']([^"\']{4,})["\']', text):
        k = m.group(1)
        v = m.group(2)
        if len(v.strip()) >= 8 and not is_placeholder(v):
            findings.append((f"generic_{k.lower()}", v))

    # De-duplicate
    seen = set()
    uniq = []
    for t, v in findings:
        if (t, v) in seen:
            continue
        seen.add((t, v))
        uniq.append((t, v))
    return uniq

def main():
    file_text = r'''const secretType = "OpenAI API Key";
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
    findings = extract_secrets(file_text)
    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, val in findings:
        try:
            if ftype == "openai_key":
                ok = validate_openai_key(val)
                print("[VALID]" if ok else "[INVALID]")
            elif ftype == "jwt":
                parts = val.split(".")
                if len(parts) != 3:
                    print("[INVALID]")
                    continue
                def b64url_decode(s):
                    s = s.strip()
                    pad = "=" * ((4 - len(s) % 4) % 4)
                    return base64.urlsafe_b64decode(s + pad)
                try:
                    hdr = json.loads(b64url_decode(parts[0]).decode("utf-8", "strict"))
                    payload = json.loads(b64url_decode(parts[1]).decode("utf-8", "strict"))
                    if isinstance(hdr, dict) and isinstance(payload, dict):
                        print("[VALID]")
                    else:
                        print("[INVALID]")
                except Exception:
                    print("[INVALID]")
            elif ftype == "bearer_token":
                # Unknown service; only sanity check
                v = val.strip()
                if len(v) >= 16 and not is_placeholder(v):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                v = val.strip()
                if len(v) >= 8 and not is_placeholder(v):
                    print("[VALID]")
                else:
                    print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected error, output INVALID for safety.
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)