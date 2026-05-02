import re
import sys

def is_valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_valid_aws_secret_access_key(s: str) -> bool:
    # AWS secret access key is typically 40 chars in base64-ish charset: [A-Za-z0-9/+=]
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "sample"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def main():
    try:
        # Extracted candidates from provided file content
        aws_access_key_candidates = [
            "AKIA6IPIPW7ODHGGKOWU",
            "AKIA6JPIPW7QDHGGKQWU",
            "AKIA6JPlPW7QDHGGKQWU",
        ]
        # Seen adjacent "secret-like" fragment in text (not 40 chars; likely not real AWS secret)
        secret_like_candidates = [
            "XtFY/G+Vp8/dDJyPKKMtbCY1Cb",
            "XtFY/G+Vp8/dDJypKKMtbCY1Cb",
            "XtFY/G+Vp8/dDJypKKMtbcY1Cb",
            "XtFY/G+Vp8/dDjypKKMtbCY1Cb",
        ]

        found_any = False
        outputs = []

        # Deduplicate while preserving order
        seen = set()
        aks = []
        for k in aws_access_key_candidates:
            if k not in seen:
                seen.add(k)
                aks.append(k)

        seen = set()
        sks = []
        for s in secret_like_candidates:
            s2 = s.strip()
            if s2 and s2 not in seen:
                seen.add(s2)
                sks.append(s2)

        for ak in aks:
            found_any = True
            if is_placeholder(ak):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if is_valid_aws_access_key_id(ak) else "[INVALID]")

        for sk in sks:
            # Only treat as AWS Secret Access Key if it matches strict format; otherwise ignore to avoid false positives.
            if is_valid_aws_secret_access_key(sk):
                found_any = True
                outputs.append("[INVALID]" if is_placeholder(sk) else "[VALID]")
            else:
                # Not counted as a detected secret
                pass

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)

    except Exception:
        # Must not crash; print INVALID for the one implied finding if any exception occurs.
        print("[INVALID]")

if __name__ == "__main__":
    main()