import re
import base64
import json

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "sample", "test", "dummy", "replace_me", "replace-me",
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your ", "replace ", "placeholder", "example", "sample"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access keys are typically base64-like: A-Z a-z 0-9 / + =
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    labels = []

    # Extracted exact credential string from provided file content (embedded directly).
    combined = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS Access Key ID + Secret Access Key in "AKIA...:...." form
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16})[:](\S+)", combined.strip())
    if m:
        akid, sak = m.group(1), m.group(2)

        # Validate AKID (format only per requirements)
        try:
            labels.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

        # Validate Secret Access Key (format only per requirements)
        try:
            if is_placeholder(sak):
                labels.append("[INVALID]")
            else:
                labels.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on unexpected error
        print("[INVALID]")