import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your api key",
        "todo", "tbd", "example", "sample", "test", "xxx", "placeholder", "<placeholder>"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v:
            return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if is_placeholder(sak):
        return False
    # AWS secret access keys are base64-ish charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak))

def main():
    results = []

    text = """Quarterly Report
Project: ShadowForge
Secret Type: AWS Access Key ID
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    try:
        # Extract credential patterns: AKIA...:....
        m = re.search(r"\b(AKIA[0-9A-Z]{16})\b\s*:\s*([A-Za-z0-9/+=]{40})\b", text)
        if m:
            akid = m.group(1)
            sak = m.group(2)

            # Validate Access Key ID (format only)
            results.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            # Validate Secret Access Key (format only)
            results.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")
        else:
            # Also scan for standalone AKIA keys (conservative)
            akids = set(re.findall(r"\bAKIA[0-9A-Z]{16}\b", text))
            for akid in sorted(akids):
                results.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            # Scan for possible AWS secret key assignments (very conservative; none expected here)
            # No additional detections added to avoid false positives.

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; on unexpected error, output invalid (single line).
        print("[INVALID]")

if __name__ == "__main__":
    main()