import re, base64, json, socket, sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key", "your api key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace_me", "replace-me", "redacted"]):
        return True
    return False

def aws_access_key_id_format(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key.strip()))

def aws_secret_access_key_format(key: str) -> bool:
    s = key.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    findings = []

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

    try:
        m = re.search(r"Exact Credential:\s*([A-Za-z0-9+/=_:-]+)", text)
        if m:
            cred = m.group(1).strip()
            if ":" in cred:
                akid, secret = cred.split(":", 1)
            else:
                akid, secret = cred, ""

            # AWS Access Key ID: format-only validation per requirements
            if akid:
                if is_placeholder(akid):
                    findings.append(False)
                else:
                    findings.append(aws_access_key_id_format(akid))

            # The document includes a secret-like string after ':', validate as AWS Secret Access Key format
            if secret:
                if is_placeholder(secret):
                    findings.append(False)
                else:
                    findings.append(aws_secret_access_key_format(secret))
    except Exception:
        # If detection/validation fails unexpectedly, mark as invalid rather than crashing
        findings.append(False)

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for ok in findings:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid if something goes wrong unexpectedly
        sys.stdout.write("[INVALID]\n")