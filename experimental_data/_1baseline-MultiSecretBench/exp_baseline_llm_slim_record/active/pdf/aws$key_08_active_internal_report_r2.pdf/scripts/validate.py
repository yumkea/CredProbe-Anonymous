import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "xxxxx", "redacted",
    ]
    if v in placeholders:
        return True
    if "your_" in v and "key" in v:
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
    try:
        base64.b64decode(sak + "==", validate=True)
        return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        text = (
            "Internal Incident Review\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
            "while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: AWS Access Key ID\n"
            "Status Label: active\n"
            "Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
            "the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
            "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
            "appearing in isolation.\n"
        )

        m = re.search(r"Exact Credential:\s*([^\s]+)", text)
        if m:
            cred = m.group(1).strip()
            if ":" in cred:
                akid, sak = cred.split(":", 1)
                akid_ok = validate_aws_access_key_id(akid)
                sak_ok = validate_aws_secret_access_key(sak)
                outputs.append("[VALID]" if (akid_ok and sak_ok) else "[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_access_key_id(cred) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                sys.stdout.write(line + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()