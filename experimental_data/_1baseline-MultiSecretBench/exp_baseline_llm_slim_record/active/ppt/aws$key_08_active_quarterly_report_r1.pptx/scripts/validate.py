import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "redacted", "none", "null"
    ]
    if s2 in placeholders:
        return True
    if "your_" in s2 and "key" in s2:
        return True
    return False

def validate_aws_access_key_id(a: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", a.strip()))

def validate_aws_secret_access_key(s: str) -> bool:
    s = s.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        content = (
            "Quarterly Report\n"
            "Project: ShadowForge\n"
            "Secret Type: AWS Access Key ID\n"
            "Status Label: active\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        m = re.search(r"Credential:\s*([A-Z0-9]{20})\:([^\s]+)", content)
        if m:
            akid = m.group(1).strip()
            sk = m.group(2).strip()

            if is_placeholder(akid):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            if is_placeholder(sk):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_secret_access_key(sk) else "[INVALID]")

        if not outputs:
            outputs = ["[NOT_FOUND]"]
    except Exception:
        outputs = ["[INVALID]"]

    sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    main()