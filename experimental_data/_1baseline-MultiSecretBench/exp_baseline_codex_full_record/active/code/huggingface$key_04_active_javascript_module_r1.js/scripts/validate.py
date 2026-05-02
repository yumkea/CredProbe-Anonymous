import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_hf_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = '''
const secretType = "Hugging Face API Token";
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
        findings = re.findall(r'hf_[A-Za-z0-9]{20,}', content)
        if not findings:
            print("[NOT_FOUND]")
            return
        for tok in findings:
            print(validate_hf_token(tok))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()