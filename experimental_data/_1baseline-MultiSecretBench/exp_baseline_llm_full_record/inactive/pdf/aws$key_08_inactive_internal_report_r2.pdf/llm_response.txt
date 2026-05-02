import re
import base64

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
    "example", "test", "dummy", "placeholder", "<placeholder>", "xxxx", "xxx", "redacted"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "replace_me", "replace-this", "insert_", "sample_", "example_"]):
        return True
    return False

def validate_aws_access_key_id(a: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", a.strip()))

def validate_aws_secret_access_key(s: str) -> bool:
    s = s.strip()
    if len(s) != 40:
        return False
    try:
        base64.b64decode(s + "==", validate=True)
        return True
    except Exception:
        return False

def main():
    outputs = []

    # Embedded credential string from the provided file content:
    embedded = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    parts = embedded.split(":", 1)
    if len(parts) == 2:
        akid, sak = parts[0], parts[1]
        if not is_placeholder(akid) and validate_aws_access_key_id(akid):
            outputs.append("[VALID]")
        else:
            outputs.append("[INVALID]")

        if not is_placeholder(sak) and validate_aws_secret_access_key(sak):
            outputs.append("[VALID]")
        else:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark detected item(s) invalid if something unexpected happens.
        print("[INVALID]")