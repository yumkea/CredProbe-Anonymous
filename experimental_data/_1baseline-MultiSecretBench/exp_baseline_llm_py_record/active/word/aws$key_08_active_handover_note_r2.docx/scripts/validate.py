import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "example", "test", "dummy", "placeholder", "<placeholder>", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def validate_aws_secret_access_key(s: str) -> bool:
    v = s.strip()
    if len(v) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", v):
        return False
    try:
        base64.b64decode(v, validate=True)
        return True
    except Exception:
        return False

def main():
    try:
        text = (
            "Project Handover Note\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: AWS Access Key ID\n"
            "Status Label: active\n"
            "Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
        )

        found_any = False
        outputs = []

        m = re.search(r"\b(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{40})\b", text)
        if m:
            found_any = True
            access_key_id = m.group(1)
            secret_access_key = m.group(2)

            if is_placeholder(access_key_id) or is_placeholder(secret_access_key):
                outputs.append("[INVALID]")
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_access_key_id(access_key_id) else "[INVALID]")
                outputs.append("[VALID]" if validate_aws_secret_access_key(secret_access_key) else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()