import re
import base64
import sys

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "sample", "dummy"
    ]
    if s in placeholders:
        return True
    if any(p in s for p in placeholders) and len(s) <= 40:
        return True
    return False

def validate_aws_access_key_id(v: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", v.strip()))

def validate_aws_secret_access_key(v: str) -> bool:
    s = v.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        text = (
            "Environment Access Onboarding Guide\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: AWS Access Key ID\n"
            "Status Label: inactive\n"
            "Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
        )

        found = []

        m = re.search(r"Exact Credential:\s*([A-Za-z0-9+/=:_-]+)", text)
        if m:
            cred = m.group(1).strip()
            if ":" in cred:
                akid, sk = cred.split(":", 1)
                found.append(("aws_access_key_id", akid))
                found.append(("aws_secret_access_key", sk))
            else:
                found.append(("unknown_credential", cred))

        outputs = []
        for typ, val in found:
            if is_placeholder(val):
                outputs.append("[INVALID]")
                continue

            if typ == "aws_access_key_id":
                outputs.append("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
            elif typ == "aws_secret_access_key":
                outputs.append("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
            else:
                v = val.strip()
                outputs.append("[VALID]" if (len(v) >= 8 and not is_placeholder(v)) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                sys.stdout.write(line + "\n")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()