import re
import sys

def is_cn_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s)
    if t.startswith("+"):
        t = t[1:]
    if not t.startswith("86"):
        return False
    n = t[2:]
    # Mainland China mobile numbers are 11 digits starting with 1[3-9]
    if re.fullmatch(r"1[3-9]\d{9}", n):
        return True
    # Otherwise treat as invalid for "phone_number_cn" target to avoid false positives
    return False

def main():
    found = []

    text = "Quick update on the credential rotation task. The China phone number under review is plus 861-2812345668. Marking it inactive and moving to the next item."

    # Extract phone-like patterns near "phone"
    candidates = set()
    for m in re.finditer(r"(?:\+?\d[\d\-\s]{6,}\d)", text):
        candidates.add(m.group(0))

    # Also capture explicit "plus 86..." phrasing
    for m in re.finditer(r"\bplus\s+(\d[\d\-\s]{6,}\d)\b", text, flags=re.IGNORECASE):
        candidates.add(m.group(1))

    for cand in sorted(candidates):
        if "861-2812345668" in cand or cand.strip() == "861-2812345668":
            found.append(("phone_cn", cand))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            if is_cn_phone(val):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid signal
        print("[INVALID]")
        sys.exit(0)