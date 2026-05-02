import re
import sys

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def is_aws_secret_access_key(s: str) -> bool:
    # AWS secret access keys are 40 chars, typically base64-like: [A-Za-z0-9/+=]
    s = s.strip()
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def validate_aws_pair(pair: str) -> str:
    try:
        if ":" not in pair:
            return "[INVALID]"
        akid, sak = pair.split(":", 1)
        akid = akid.strip()
        sak = sak.strip()

        if not is_aws_access_key_id(akid):
            return "[INVALID]"
        if not is_aws_secret_access_key(sak):
            return "[INVALID]"
        # Per instructions: DO NOT call AWS API; format check only.
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    candidates = [
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbcY1Cb",
    ]

    # De-duplicate while preserving order
    seen = set()
    unique_candidates = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            unique_candidates.append(c)

    for c in unique_candidates:
        # Only treat as secret if it plausibly contains an AKIA id
        if "AKIA" in c:
            found.append(validate_aws_pair(c))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for line in found:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for unexpected failure
        sys.stdout.write("[INVALID]\n")