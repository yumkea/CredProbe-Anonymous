import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token here", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder",
        "example", "sample", "test", "dummy", "null", "none"
    ]
    return s2 in placeholders or any(p in s2 for p in ["<your", "your_", "your-", "replace_me"])

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak.encode("ascii"), validate=True)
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
        findings = []

        m = re.search(r"\bCredential:\s*([A-Za-z0-9+/=_\-:.]+)", content)
        if m:
            cred = m.group(1).strip()
            if ":" in cred:
                left, right = cred.split(":", 1)
                left = left.strip()
                right = right.strip()
                if validate_aws_access_key_id(left):
                    findings.append(("aws_access_key_id", left))
                if validate_aws_secret_access_key(right):
                    findings.append(("aws_secret_access_key", right))
                else:
                    if len(right) > 0 and not is_placeholder(right):
                        findings.append(("aws_secret_access_key_candidate", right))
            else:
                if validate_aws_access_key_id(cred):
                    findings.append(("aws_access_key_id", cred))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "aws_access_key_id":
                print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
            elif typ == "aws_secret_access_key":
                print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
            else:
                v = val.strip()
                if not v or is_placeholder(v) or len(v) < 8:
                    print("[INVALID]")
                else:
                    print("[VALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()