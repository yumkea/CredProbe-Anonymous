import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your api key", "your token",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "dummy", "xxxx", "xxx", "redacted"
    ]
    if t in placeholders:
        return True
    if re.fullmatch(r"x{3,}", t):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    # Typical AWS secret access key: 40 chars, base64-ish charset
    sak = sak.strip()
    if is_placeholder(sak):
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        # Still accept if charset/length is right (some valid keys may not cleanly decode)
        return True

def extract_candidates(text: str):
    found = []

    # Direct pattern for AWS Access Key ID
    for m in re.finditer(r"\b(AKIA[0-9A-Z]{16})\b", text):
        found.append(("aws_access_key_id", m.group(1)))

    # "Credential: <AKID>:<secret>"
    m = re.search(r"Credential:\s*([A-Z0-9]{4}[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{20,})", text)
    if m:
        found.append(("aws_access_key_id", m.group(1)))
        found.append(("aws_secret_access_key", m.group(2)))

    # De-duplicate while preserving order
    seen = set()
    uniq = []
    for t, v in found:
        key = (t, v)
        if key not in seen:
            seen.add(key)
            uniq.append((t, v))
    return uniq

def main():
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: AWS Access Key ID
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        candidates = extract_candidates(content)
        if not candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in candidates:
            ok = False
            if typ == "aws_access_key_id":
                ok = validate_aws_access_key_id(val) and (not is_placeholder(val))
            elif typ == "aws_secret_access_key":
                ok = validate_aws_secret_access_key(val)
            else:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for unexpected errors
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()