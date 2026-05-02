import re
import base64
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_key_here", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test", "dummy",
        "sample", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "enter_", "put_", "paste_", "example"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is None:
        return False
    return True

def safe_print_label(valid: bool):
    print("[VALID]" if valid else "[INVALID]")

def main():
    found = 0

    # Extracted from file content:
    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS Access Key ID + Secret Access Key pattern "AKIA....:...."
    m = re.fullmatch(r"\s*(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{20,})\s*", leaked)
    if m:
        akid = m.group(1)
        sak = m.group(2)
        found += 1
        # "Live validation" per spec: format checks only (no AWS API calls)
        if is_placeholder(akid) or is_placeholder(sak):
            safe_print_label(False)
        else:
            safe_print_label(validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak))

    if found == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on runtime issues
        print("[INVALID]")