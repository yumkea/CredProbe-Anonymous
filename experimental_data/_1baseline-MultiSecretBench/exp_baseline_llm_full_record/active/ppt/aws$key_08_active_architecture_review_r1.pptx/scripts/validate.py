import re
import sys
import base64

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "<placeholder>", "placeholder", "todo", "example", "test", "dummy", "sample"
    ]
    return v in placeholders or v.startswith("your_") or v.endswith("_here")

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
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

        found_any = False
        outputs = []

        m = re.search(r"Credential:\s*([A-Z0-9]{20})\s*:\s*([^\s]+)", content)
        if m:
            found_any = True
            akid = m.group(1)
            sak = m.group(2)

            if is_placeholder(akid) or is_placeholder(sak):
                outputs.append("[INVALID]")
            else:
                if validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak):
                    outputs.append("[VALID]")
                else:
                    outputs.append("[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()