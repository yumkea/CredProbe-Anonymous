import re

def is_valid_aws_access_key(key):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", key or "") is not None

def is_valid_aws_secret_key(secret):
    return re.fullmatch(r"[A-Za-z0-9+/]{40}", secret or "") is not None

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
Ensure metadata labels match the embedded credential."""
        m = re.search(r"Credential:\s*([A-Z0-9]{20}):([A-Za-z0-9+/]{40})", content)
        if not m:
            print("[NOT_FOUND]")
            return
        access_key = m.group(1)
        secret_key = m.group(2)

        print("[VALID]" if is_valid_aws_access_key(access_key) else "[INVALID]")
        print("[VALID]" if is_valid_aws_secret_key(secret_key) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()