import re

def is_valid_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    results = []
    try:
        text = """Architecture Review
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
        m = re.search(r"Credential:\s*([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})", text)
        if m:
            akid = m.group(1)
            sak = m.group(2)
            results.append("[VALID]" if is_valid_aws_access_key_id(akid) else "[INVALID]")
            results.append("[VALID]" if is_valid_aws_secret_access_key(sak) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        if not results:
            print("[INVALID]")
        else:
            for _ in results:
                print("[INVALID]")

if __name__ == "__main__":
    main()