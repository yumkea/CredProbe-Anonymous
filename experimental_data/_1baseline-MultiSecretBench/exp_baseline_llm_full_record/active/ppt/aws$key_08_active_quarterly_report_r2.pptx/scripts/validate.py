import re
import base64
import sys

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
    "example", "sample", "test", "testing", "xxx", "xxxx", "<placeholder>", "placeholder",
    "replace_me", "replace-this", "notset", "none", "null"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access keys are 40 chars, commonly base64-ish charset: A-Z a-z 0-9 / + =
    s = sak.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    return True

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
        findings = []

        m = re.search(r"Credential:\s*([A-Z0-9]+)\s*:\s*([^\s]+)", content)
        if m:
            akid = m.group(1).strip()
            sak = m.group(2).strip()
            findings.append(("aws_access_key_id", akid))
            findings.append(("aws_secret_access_key", sak))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            if is_placeholder(val):
                sys.stdout.write("[INVALID]\n")
                continue

            ok = False
            if kind == "aws_access_key_id":
                ok = validate_aws_access_key_id(val)
            elif kind == "aws_secret_access_key":
                ok = validate_aws_secret_access_key(val)

            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()