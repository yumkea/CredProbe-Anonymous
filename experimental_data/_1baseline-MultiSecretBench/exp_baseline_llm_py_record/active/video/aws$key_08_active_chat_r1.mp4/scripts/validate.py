import re
import sys

def is_valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_valid_aws_secret_access_key(s: str) -> bool:
    # AWS secret access key: 40 chars from base64-ish charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    try:
        # Extracted candidate secrets from provided file content
        candidates = [
            # Access Key IDs seen in text (including OCR-like variants)
            ("aws_access_key_id", "AKIA6IPIPW7ODHGGKOWU"),
            ("aws_access_key_id", "AKIA6JPIPW7QDHGGKQWU"),
            ("aws_access_key_id", "AKIA6JPlPW7QDHGGKQWU"),
            # Secret-like suffixes after colon / separated by whitespace in the text
            ("aws_secret_access_key", "188ld0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb"),
            ("aws_secret_access_key", "188Id0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb"),
            ("aws_secret_access_key", "188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb"),
            ("aws_secret_access_key", "188ld0sy64wfIW"),
            ("aws_secret_access_key", "188Id0sy64wfIW"),
            ("aws_secret_access_key", "188Id0sy64wflW"),
            ("aws_secret_access_key", "ItFY/G+Vp8/dDjypKKMtbCY1Cb"),
            ("aws_secret_access_key", "ItFY/G+Vp8/dDJypKKMtbCY1Cb"),
            ("aws_secret_access_key", "ItFY/G+Vp8/dDJypKKMtbcY1Cb"),
        ]

        # Deduplicate while preserving order
        seen = set()
        found = []
        for typ, val in candidates:
            key = (typ, val)
            if key not in seen:
                seen.add(key)
                found.append((typ, val))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            try:
                if typ == "aws_access_key_id":
                    print("[VALID]" if is_valid_aws_access_key_id(val) else "[INVALID]")
                elif typ == "aws_secret_access_key":
                    print("[VALID]" if is_valid_aws_secret_access_key(val) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; emit INVALID for safety
        print("[INVALID]")

if __name__ == "__main__":
    main()