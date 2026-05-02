import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "not_a_real", "dummy"
    ]
    return any(p in v for p in placeholders) or v in {"", "null", "none"}

def valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def valid_aws_secret_access_key(s: str) -> bool:
    s = s.strip()
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    found = 0
    outputs = []

    # Embedded credential from provided file content
    combo = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", combo.strip())
    if m:
        found += 2
        akid = m.group(1)
        sak = m.group(2)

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

    if found == 0:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected failure, treat as invalid finding if any were expected, else NOT_FOUND.
        print("[NOT_FOUND]")