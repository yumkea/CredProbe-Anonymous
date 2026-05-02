import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "dummy", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{6,}", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access key is 40 chars; allowed charset commonly [A-Za-z0-9/+=]
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak))

def main():
    try:
        text = """const secretType = "AWS Access Key ID";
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

        # Extract leakedSecret specifically (avoid broad false positives)
        m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', text)
        if m:
            leaked = m.group(1).strip()
            if ":" in leaked:
                left, right = leaked.split(":", 1)
                left = left.strip()
                right = right.strip()
                # Validate as AWS Access Key ID + Secret Access Key
                findings.append(("aws_access_key_id", left))
                findings.append(("aws_secret_access_key", right))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            if not val or is_placeholder(val):
                sys.stdout.write("[INVALID]\n")
                continue

            ok = False
            if kind == "aws_access_key_id":
                ok = validate_aws_access_key_id(val)
            elif kind == "aws_secret_access_key":
                ok = validate_aws_secret_access_key(val)
            else:
                ok = False

            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not raise; treat as invalid for any implicit validation
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()