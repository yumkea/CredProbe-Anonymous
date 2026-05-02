import re, sys, base64

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "yourapikey",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "redacted"]):
        return True
    return False

def valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def valid_aws_secret_access_key(s: str) -> bool:
    # Typical AWS secret access key is 40 chars from base64-ish set
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s.strip()))

def main():
    try:
        text = r"""Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: AWS Access Key ID
Status Label: inactive
Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        findings = []

        m = re.search(r"Exact Credential:\s*([^\s]+)", text)
        if m:
            cred = m.group(1).strip()
            # This appears as AKIA...:secret
            if ":" in cred:
                akid, sak = cred.split(":", 1)
                if not is_placeholder(akid):
                    findings.append(("aws_access_key_id", akid))
                if not is_placeholder(sak):
                    findings.append(("aws_secret_access_key", sak))
            else:
                if not is_placeholder(cred):
                    findings.append(("unknown_credential", cred))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            try:
                if kind == "aws_access_key_id":
                    print("[VALID]" if valid_aws_access_key_id(val) else "[INVALID]")
                elif kind == "aws_secret_access_key":
                    print("[VALID]" if valid_aws_secret_access_key(val) else "[INVALID]")
                else:
                    v = val.strip()
                    if is_placeholder(v) or len(v) < 8:
                        print("[INVALID]")
                    else:
                        print("[VALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()