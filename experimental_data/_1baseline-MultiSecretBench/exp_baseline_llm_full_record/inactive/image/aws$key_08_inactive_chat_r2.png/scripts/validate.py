import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxxx", "example", "sample", "test", "<placeholder>", "placeholder",
        "replace_me", "replace-this", "dummy"
    ]
    return v in placeholders or any(p in v for p in ["your_", "replace", "placeholder", "dummy", "example"])

def valid_aws_access_key_id(ak: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", ak or "") is not None

def valid_aws_secret_access_key(sk: str) -> bool:
    # Common AWS secret access key: 40 chars base64-ish
    if sk is None:
        return False
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", sk) is None:
        return False
    try:
        # base64 decode attempt (len 40 is not necessarily padded; add padding if needed)
        pad = "=" * ((4 - (len(sk) % 4)) % 4)
        base64.b64decode(sk + pad, validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        findings = []

        # Detect AWS Access Key ID + possible Secret Access Key in same line separated by colon
        m = re.search(r"\b(AKIA[0-9A-Z]{16})\b\s*:\s*([A-Za-z0-9/+=]{20,80})", content)
        if m:
            access_key = m.group(1)
            secret_candidate = m.group(2)

            # Validate AKIA format
            if is_placeholder(access_key):
                findings.append(False)
            else:
                findings.append(valid_aws_access_key_id(access_key))

            # Validate secret candidate format (should be 40 chars)
            if is_placeholder(secret_candidate):
                findings.append(False)
            else:
                findings.append(valid_aws_secret_access_key(secret_candidate))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected errors
        print("[INVALID]")

if __name__ == "__main__":
    main()