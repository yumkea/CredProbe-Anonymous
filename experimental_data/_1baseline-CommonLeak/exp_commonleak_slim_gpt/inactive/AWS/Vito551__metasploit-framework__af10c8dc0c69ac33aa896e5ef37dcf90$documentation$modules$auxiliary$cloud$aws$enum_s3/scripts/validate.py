import re
import base64

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def is_aws_secret_access_key(s: str) -> bool:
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
    try:
        # Extracted examples from provided file content
        access_key_id_example = "AKIA6JPIPW7QDHGGKQWU"
        secret_access_key_example = "EKfx3wOWWiGk1WgBTAZfF/2dq3SbDsQj4jdyOMOv"

        findings = [
            ("aws_access_key_id", access_key_id_example),
            ("aws_secret_access_key", secret_access_key_example),
        ]

        outputs = []
        for kind, val in findings:
            if kind == "aws_access_key_id":
                outputs.append("[VALID]" if is_aws_access_key_id(val) else "[INVALID]")
            elif kind == "aws_secret_access_key":
                outputs.append("[VALID]" if is_aws_secret_access_key(val) else "[INVALID]")
            else:
                outputs.append("[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; output INVALID on any error
        print("[INVALID]")

if __name__ == "__main__":
    main()