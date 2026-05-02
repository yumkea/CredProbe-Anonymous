import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "xxx", "example", "sample", "test", "<placeholder>", "placeholder",
        "insert", "replace"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "xxx", "placeholder", "changeme", "replace_me"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access key is 40 chars, typically base64-ish charset
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is None:
        return False
    if is_placeholder(sak):
        return False
    try:
        # Must be decodable as base64 (with padding if needed)
        padded = sak + "=" * ((4 - (len(sak) % 4)) % 4)
        base64.b64decode(padded, validate=False)
    except Exception:
        return False
    return True

def main():
    outputs = []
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
        # Extract AWS key pair from "Credential: <AKIA...>:<secret>"
        m = re.search(r"Credential:\s*(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{20,80})", content)
        if m:
            akid = m.group(1)
            sak = m.group(2)

            # Validate AKID (format only)
            outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            # Validate Secret Access Key (format + base64 decodability heuristic)
            # Must be exactly 40 chars to be considered valid per requirement
            if len(sak) != 40:
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Never crash; emit INVALID for this run if something unexpected happens
        # (If nothing was detected before crash, still emit INVALID to avoid NOT_FOUND false negative)
        try:
            if outputs:
                for _ in outputs:
                    print("[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            # As a last resort, ensure clean exit with no further output
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)