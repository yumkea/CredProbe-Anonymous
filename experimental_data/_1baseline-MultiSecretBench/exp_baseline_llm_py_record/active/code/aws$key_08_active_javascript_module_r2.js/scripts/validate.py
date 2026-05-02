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
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder",
        "example", "test", "dummy", "sample", "replace_me", "replace-me",
        "not_a_real", "not-real", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your ", "insert ", "put ", "replace ", "enter "]):
        if any(k in v for k in ["key", "token", "secret", "password"]):
            return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access key is 40 chars, typically base64-like charset
    sak = sak.strip()
    if len(sak) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak))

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
        found_any = False
        outputs = []

        # Extract leakedSecret explicitly and also scan for possible AWS AKIA patterns
        m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', file_text)
        candidates = []
        if m:
            candidates.append(m.group(1))

        # Also scan for embedded AKIA tokens generally
        for am in re.finditer(r"\b(AKIA[0-9A-Z]{16})\b", file_text):
            candidates.append(am.group(1))

        # Deduplicate preserving order
        seen = set()
        dedup = []
        for c in candidates:
            if c not in seen:
                seen.add(c)
                dedup.append(c)

        for c in dedup:
            c_stripped = c.strip()
            if ":" in c_stripped:
                parts = c_stripped.split(":", 1)
                akid = parts[0].strip()
                sak = parts[1].strip()
                # Validate both by format only (per instructions: no AWS API call)
                found_any = True
                if is_placeholder(akid) or is_placeholder(sak):
                    outputs.append("[INVALID]")
                else:
                    if validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak):
                        outputs.append("[VALID]")
                    else:
                        outputs.append("[INVALID]")
            else:
                # If only AKID found, validate it alone
                if validate_aws_access_key_id(c_stripped):
                    found_any = True
                    if is_placeholder(c_stripped):
                        outputs.append("[INVALID]")
                    else:
                        outputs.append("[VALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)

    except Exception:
        # Must not crash; print INVALID for any unexpected exception
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()