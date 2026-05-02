import re
import requests

FILE_TEXT = """const secretType = "Hugging Face API Token";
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
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
    "dummy", "sample", "replace_me", "replace-with-your-key", "insert_key_here"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["<your", "your_", "your-", "replace", "example", "dummy", "testtoken", "test_token"]):
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token or ""):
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

def find_hf_tokens(text: str):
    tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{20,200}\b", text))
    return sorted(tokens)

def main():
    results_printed = 0
    try:
        hf_tokens = find_hf_tokens(FILE_TEXT)
        for tok in hf_tokens:
            ok = validate_hf_token(tok)
            print("[VALID]" if ok else "[INVALID]")
            results_printed += 1

        if results_printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        if results_printed == 0:
            print("[INVALID]")

if __name__ == "__main__":
    main()