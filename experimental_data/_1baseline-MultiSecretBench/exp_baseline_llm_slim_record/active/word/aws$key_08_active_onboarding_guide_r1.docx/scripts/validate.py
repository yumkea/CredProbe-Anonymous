import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    if t in {"", "null", "none", "nil"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "replace_me", "replace-with", "<placeholder>", "placeholder", "example", "dummy",
        "todo", "fixme", "xxxx", "xxx", "test", "sample"
    ]
    return any(p in t for p in placeholders)

def aws_access_key_id_valid(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def aws_secret_access_key_format_valid(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak, validate=False)
        return True
    except Exception:
        return False

def main():
    found = 0
    outputs = []

    # Embedded exact credential from file content
    credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS Access Key ID + Secret Access Key combo in a single token "AKIA...:...."
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\:([^\s]+)", credential.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2)
        # Validate AKID
        found += 1
        if is_placeholder(akid):
            outputs.append("[INVALID]")
        else:
            outputs.append("[VALID]" if aws_access_key_id_valid(akid) else "[INVALID]")
        # Validate SAK format (no AWS API calls per requirement)
        found += 1
        if is_placeholder(sak):
            outputs.append("[INVALID]")
        else:
            outputs.append("[VALID]" if aws_secret_access_key_format_valid(sak) else "[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)