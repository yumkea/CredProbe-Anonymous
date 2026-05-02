import re, sys, base64, json

PLACEHOLDERS = {
    "xxx","xxxx","changeme","change_me","your_key_here","yourapikey","your_api_key","your_api_key_here",
    "todo","tbd","placeholder","<placeholder>","example","test","sample","dummy","null","none","na","n/a"
}

def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'").strip()
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if any(p in lv for p in ["your_", "replace", "changeme", "placeholder", "example", "dummy"]):
        return True
    if re.fullmatch(r"x{3,}", lv):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    try:
        text = """Quarterly Report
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
        found = []

        m = re.search(r"\bCredential:\s*([A-Za-z0-9+/=:_\-\.\|]+)", text)
        if m:
            cred = m.group(1).strip()
            # AWS Access Key ID : Secret Access Key (common snapshot form)
            if ":" in cred:
                left, right = cred.split(":", 1)
                left = left.strip()
                right = right.strip()
                if left.startswith("AKIA") and len(left) == 20:
                    found.append(("aws_akid", left))
                    found.append(("aws_sak", right))

        outputs = []

        for kind, val in found:
            if not val or is_placeholder(val):
                outputs.append("[INVALID]")
                continue

            if kind == "aws_akid":
                outputs.append("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
            elif kind == "aws_sak":
                outputs.append("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
            else:
                outputs.append("[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)

    except Exception:
        # Must not crash; treat as invalid finding only if something was found, else NOT_FOUND.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()