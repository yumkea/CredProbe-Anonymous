import re
import sys

def is_valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def looks_like_aws_secret_key(s: str) -> bool:
    s = s.strip()
    s = s.replace(" ", "")
    # AWS secret access keys are 40 chars, typically base64-ish charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    try:
        # Extracted from provided text content (hardcoded, no file I/O):
        aws_access_key_id = "AKIA6JPIPW7QDHGGKQWU"

        # Candidate secret parts appeared after ":" with some inconsistent spacing/casing across repeats.
        # Normalize by removing spaces.
        candidate_secret_1 = "188Id0sy64wfIW XtFY/G+Vp8/dDJypKKMtbcY1Cb".replace(" ", "")
        candidate_secret_2 = "188Id0sy64wfIW XtFY/G+Vp8/dDjypKKMtbCY1Cb".replace(" ", "")
        candidate_secret_3 = "188ld0sy64wflWXtFY/G+Vp8/dDJypKKMtbcY1Cb".replace(" ", "")
        candidate_secret_4 = "188Id0sy64wflW XtFY/G+Vp8/dDjypKKMtbCY1Cb".replace(" ", "")
        candidate_secret_5 = "188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbCY1Cb".replace(" ", "")

        found_any = False
        results = []

        # AWS Access Key ID format validation (no API call per requirements)
        found_any = True
        results.append("[VALID]" if is_valid_aws_access_key_id(aws_access_key_id) else "[INVALID]")

        # AWS Secret Access Key format validation (best-effort; only if it matches expected 40-char pattern)
        secrets = [candidate_secret_1, candidate_secret_2, candidate_secret_3, candidate_secret_4, candidate_secret_5]
        for sec in secrets:
            if looks_like_aws_secret_key(sec):
                found_any = True
                results.append("[VALID]")
            else:
                # Only treat as a detected secret if it plausibly looks like one; here it doesn't match the pattern.
                pass

        if not found_any or not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; mark validation failed for the detected item(s)
        print("[INVALID]")

if __name__ == "__main__":
    main()