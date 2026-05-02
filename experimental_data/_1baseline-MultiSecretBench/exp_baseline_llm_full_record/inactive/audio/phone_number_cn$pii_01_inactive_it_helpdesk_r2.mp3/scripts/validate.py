import re
import sys

def is_valid_cn_phone_e164(s: str) -> bool:
    s = s.strip()
    if not s.startswith("+"):
        return False
    digits = re.sub(r"\D", "", s)
    # China country code 86, mainland mobile numbers are 11 digits starting with 1[3-9]
    if not digits.startswith("86"):
        return False
    national = digits[2:]
    if len(national) != 11:
        return False
    if not re.fullmatch(r"1[3-9]\d{9}", national):
        return False
    return True

def main():
    results = []

    text = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 8612812345668. Current classification in the portal is inactive. Please rotate after confirming.\n"

    # Extract phone-like candidates; include "plus 86..." pattern
    candidates = set()

    # "plus 8612812345668" => treat as +8612812345668
    for m in re.finditer(r"\bplus\s*(86\d{8,14})\b", text, re.IGNORECASE):
        candidates.add("+" + m.group(1))

    # Also catch explicit +86...
    for m in re.finditer(r"\+86\d{8,14}\b", text):
        candidates.add(m.group(0))

    # Validate detected phones (PII)
    for cand in sorted(candidates):
        if is_valid_cn_phone_e164(cand):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens.
        # If there were no detections, still must output NOT_FOUND.
        try:
            print("[NOT_FOUND]")
        except Exception:
            pass
        sys.exit(0)