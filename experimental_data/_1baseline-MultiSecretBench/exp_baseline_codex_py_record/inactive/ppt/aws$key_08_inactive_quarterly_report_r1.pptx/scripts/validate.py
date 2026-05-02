import re

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v or "") is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v or "") is not None

def main():
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: AWS Access Key ID
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        m = re.search(r"Credential:\s*([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})", content)
        if not m:
            print("[NOT_FOUND]")
            return
        akid = m.group(1)
        secret = m.group(2)

        print("[VALID]" if is_valid_aws_access_key_id(akid) else "[INVALID]")
        print("[VALID]" if is_valid_aws_secret_access_key(secret) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()