import re
import base64
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "replace_me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    # AWS secret is typically base64-ish charset
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is not None

def safe_print_label(ok: bool):
    print("[VALID]" if ok else "[INVALID]")

def main():
    found_any = False

    # Extracted from file content
    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS Access Key ID + Secret Access Key in "AKIA...:...." form
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16})[:](.+)", leaked_secret.strip())
    if m:
        found_any = True
        akid = m.group(1)
        sak = m.group(2).strip()

        # Validate Access Key ID format (no AWS API call per instructions)
        safe_print_label(validate_aws_access_key_id(akid) and not is_placeholder(akid))

        # Validate Secret Access Key format
        safe_print_label(validate_aws_secret_access_key(sak) and not is_placeholder(sak))

    # Additionally, scan for other obvious tokens in the provided content (hardcoded)
    # (No additional secrets/PII present beyond leaked_secret in this snippet.)

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        # Ensure requests has a default timeout if ever used (not used here)
        requests_timeout = 5
        main()
    except Exception:
        # Must not crash; mark as invalid for the single discovered item count is unknown here.
        # If nothing was found before exception, output NOT_FOUND is safer? Spec says print INVALID on error.
        print("[INVALID]")