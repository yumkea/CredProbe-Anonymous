import re
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "your_api_key_here", "<placeholder>", "placeholder", "dummy", "sample"
    }
    return s in placeholders

def validate_hf_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        file_text = """const secretType = "Hugging Face API Token";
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
        findings = []

        hf_tokens = set(re.findall(r'\bhf_[A-Za-z0-9]{20,}\b', file_text))
        for t in hf_tokens:
            findings.append(("hf_token", t))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for typ, val in findings:
                if typ == "hf_token":
                    print("[VALID]" if validate_hf_token(val) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")