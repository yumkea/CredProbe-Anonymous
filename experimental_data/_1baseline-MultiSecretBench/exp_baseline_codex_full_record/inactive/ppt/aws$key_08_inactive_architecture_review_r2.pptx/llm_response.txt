import re

def is_aws_access_key_id(value: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", value or "") is not None

def is_aws_secret_access_key(value: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", value or "") is not None

if __name__ == "__main__":
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: AWS Access Key ID
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        m = re.search(r"Credential:\s*([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})", text)
        if not m:
            print("[NOT_FOUND]")
        else:
            access_key = m.group(1)
            secret_key = m.group(2)
            print("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")
            print("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")
    except Exception:
        print("[INVALID]")