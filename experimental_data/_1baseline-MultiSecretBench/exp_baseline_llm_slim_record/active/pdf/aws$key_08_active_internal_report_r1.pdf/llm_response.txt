import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    return s2 in placeholders or all(c == "x" for c in s2) or "your_" in s2

def aws_access_key_id_format(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def aws_secret_access_key_format(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    found = []

    text = r"""Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: AWS Access Key ID
Status Label: active
Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

    # Extract the explicit credential (AKID:Secret)
    m = re.search(r"\b(AKIA[0-9A-Z]{16})\:([^\s]+)\b", text)
    if m:
        akid = m.group(1)
        sak = m.group(2)
        found.append(("aws_akid", akid))
        found.append(("aws_sak", sak))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        try:
            if typ == "aws_akid":
                sys.stdout.write("[VALID]\n" if (not is_placeholder(val) and aws_access_key_id_format(val)) else "[INVALID]\n")
            elif typ == "aws_sak":
                # Format check only; also attempt base64 decode of a padded variant as a sanity check
                ok = (not is_placeholder(val)) and aws_secret_access_key_format(val)
                if ok:
                    try:
                        pad = "=" * ((4 - (len(val) % 4)) % 4)
                        base64.b64decode((val + pad).encode("ascii"), validate=False)
                    except Exception:
                        pass
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, mark as invalid for a single item
        sys.stdout.write("[INVALID]\n")