import re
import base64

def is_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v):
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is None:
        return False
    try:
        base64.b64decode(v + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: AWS Access Key ID
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        results = []

        m = re.search(r"Credential:\s*([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})", text)
        if m:
            access_key = m.group(1)
            secret_key = m.group(2)

            results.append("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")
            results.append("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()