import re
import base64

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "sample", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    v = sak.strip()
    if not (30 <= len(v) <= 64):
        return False
    if is_placeholder(v):
        return False
    # AWS secret access keys are typically 40 chars, base64-ish charset
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", v):
        return False
    return True

def main():
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wflW
ItFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        found = []

        # Detect AWS Access Key ID
        for m in re.finditer(r"\bAKIA[0-9A-Z]{16}\b", text):
            found.append(("aws_access_key_id", m.group(0)))

        # Detect candidate AWS Secret Access Key in vicinity (base64-ish, 40 chars)
        # Search for 40-char base64-ish tokens, excluding the Access Key itself.
        for m in re.finditer(r"(?<![A-Za-z0-9])[A-Za-z0-9/+=]{40}(?![A-Za-z0-9])", text.replace("\n", " ")):
            tok = m.group(0)
            if tok.startswith("AKIA"):
                continue
            found.append(("aws_secret_access_key", tok))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "aws_access_key_id":
                print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
            elif kind == "aws_secret_access_key":
                print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()