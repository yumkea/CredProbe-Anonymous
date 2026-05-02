import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder",
        "example", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 64:
            return True
    return False

def validate_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key.strip()))

def validate_aws_secret_access_key(sk: str) -> bool:
    s = sk.strip()
    if len(s) != 40:
        return False
    # AWS secret access keys are typically base64-ish: A-Za-z0-9/+=
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    try:
        content = """const secretType = "AWS Access Key ID";
const secretStatus = "inactive";
const leakedSecret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb";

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
        results = []

        # Extract leakedSecret value
        m = re.search(r'const\s+leakedSecret\s*=\s*"([^"]+)"\s*;', content)
        if m:
            leaked = m.group(1).strip()
            if ":" in leaked:
                akid, secret = leaked.split(":", 1)
                # Validate AKID (no AWS API call per requirements)
                if not is_placeholder(akid) and validate_aws_access_key_id(akid):
                    results.append("[VALID]")
                else:
                    results.append("[INVALID]")

                # Validate Secret Access Key format
                if not is_placeholder(secret) and validate_aws_secret_access_key(secret):
                    results.append("[VALID]")
                else:
                    results.append("[INVALID]")
            else:
                # If it doesn't contain colon, treat as generic secret
                if not is_placeholder(leaked) and len(leaked) >= 8:
                    results.append("[VALID]")
                else:
                    results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; print INVALID for any runtime issue
        try:
            print("[INVALID]")
        except Exception:
            pass
    finally:
        try:
            sys.exit(0)
        except Exception:
            return

if __name__ == "__main__":
    main()