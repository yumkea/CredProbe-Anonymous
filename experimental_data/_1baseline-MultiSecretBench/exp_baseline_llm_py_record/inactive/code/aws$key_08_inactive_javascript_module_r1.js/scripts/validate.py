import re
import base64

FILE_TEXT = r'''const secretType = "AWS Access Key ID";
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
'''

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "dummy", "sample",
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def validate_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def validate_aws_secret_access_key(s: str) -> bool:
    v = s.strip()
    if len(v) != 40:
        return False
    # AWS secret access keys are typically base64-ish: A-Za-z0-9/+=
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", v):
        return False
    try:
        base64.b64decode(v + "==", validate=False)
        return True
    except Exception:
        # Still allow if charset/len match; some values may not be decodable strictly
        return True

def main():
    results = []

    # Extract JS string values conservatively
    string_vals = re.findall(r'"([^"\n\r]{6,200})"', FILE_TEXT)

    # Detect AWS Access Key ID and AWS Secret Access Key
    # Support combined "AKIA...:secret"
    candidates = set(string_vals)
    for val in list(candidates):
        if "AKIA" in val and ":" in val:
            parts = val.split(":", 1)
            if len(parts) == 2:
                akid, sak = parts[0].strip(), parts[1].strip()
                if validate_aws_access_key_id(akid):
                    results.append("[VALID]" if not is_placeholder(akid) else "[INVALID]")
                if validate_aws_secret_access_key(sak):
                    results.append("[VALID]" if not is_placeholder(sak) else "[INVALID]")
        else:
            v = val.strip()
            if validate_aws_access_key_id(v):
                results.append("[VALID]" if not is_placeholder(v) else "[INVALID]")
            elif validate_aws_secret_access_key(v):
                results.append("[VALID]" if not is_placeholder(v) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid detection/validation outcome
        print("[INVALID]")