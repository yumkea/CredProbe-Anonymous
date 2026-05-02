import re
import sys
import base64

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "sample", "test",
        "dummy", "null", "none"
    ]
    if s2 in placeholders:
        return True
    if "your_" in s2 and ("key" in s2 or "token" in s2 or "secret" in s2 or "password" in s2):
        return True
    return False

def validate_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def validate_aws_secret_access_key(s: str) -> bool:
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        file_text = """const secretType = "AWS Access Key ID";
const secretStatus = "active";
const leakedSecret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb";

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

        # Detect AWS Access Key ID + Secret Access Key in combined form "AKIA...:...."
        for m in re.finditer(r"(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{40})", file_text):
            akid = m.group(1)
            sak = m.group(2)
            findings.append(("aws_access_key_id", akid))
            findings.append(("aws_secret_access_key", sak))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if is_placeholder(val):
                print("[INVALID]")
                continue

            if kind == "aws_access_key_id":
                print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
            elif kind == "aws_secret_access_key":
                print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; treat as invalid per item, but since we don't know count, output one INVALID.
        print("[INVALID]")

if __name__ == "__main__":
    main()