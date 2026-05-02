import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxxxxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def valid_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def valid_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access keys are base64-ish: A-Z a-z 0-9 / + =
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        return False
    return True

def main():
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

        found = []

        # Extract AWS Access Key ID + Secret Access Key from the embedded "Exact Credential: <AKIA...>:<secret>"
        m = re.search(r"Exact Credential:\s*(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{20,80})", text)
        if m:
            akid = m.group(1).strip()
            sak = m.group(2).strip()
            found.append(("aws_access_key_id", akid))
            found.append(("aws_secret_access_key", sak))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            try:
                if is_placeholder(value):
                    print("[INVALID]")
                    continue

                if kind == "aws_access_key_id":
                    print("[VALID]" if valid_aws_access_key_id(value) else "[INVALID]")
                elif kind == "aws_secret_access_key":
                    print("[VALID]" if valid_aws_secret_access_key(value) else "[INVALID]")
                else:
                    # Should not happen; conservative
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; output INVALID per discovered item count is unknown; conservative single INVALID
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)