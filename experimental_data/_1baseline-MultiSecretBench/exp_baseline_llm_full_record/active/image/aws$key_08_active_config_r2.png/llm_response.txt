import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "example", "test", "dummy", "sample",
        "replace_me", "enter", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace", "placeholder", "example", "sample"]):
        return True
    return False

def valid_aws_access_key_id(a: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", a.strip()))

def valid_aws_secret_access_key(s: str) -> bool:
    s = s.strip()
    if len(s) != 40:
        return False
    try:
        base64.b64decode(s + "==", validate=True)
        return True
    except Exception:
        return False

def main():
    # Embedded extracted secret from provided file content
    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    outputs = []

    # Detect AWS Access Key ID + Secret Access Key combo in LEAKED_SECRET
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.+)", leaked.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2)

        # Per requirements: AWS keys are validated by format only (no AWS API call)
        try:
            if is_placeholder(akid) or not valid_aws_access_key_id(akid):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]")
        except Exception:
            outputs.append("[INVALID]")

        try:
            if is_placeholder(sak) or not valid_aws_secret_access_key(sak):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not print [ERROR]; fail closed
        print("[INVALID]")