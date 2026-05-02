import re
import sys

def luhn_check(num: str) -> bool:
    if not num.isdigit():
        return False
    total = 0
    alt = False
    for ch in reversed(num):
        d = ord(ch) - 48
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0

def extract_card_numbers(text: str):
    # Match digit groups separated by spaces/commas/hyphens, totaling 16-19 digits after cleanup
    candidates = set()
    for m in re.finditer(r'\b(?:\d[\d,\s-]{12,}\d)\b', text):
        raw = m.group(0)
        digits = re.sub(r'\D', '', raw)
        if 16 <= len(digits) <= 19:
            candidates.add(digits)
    return sorted(candidates)

def main():
    try:
        content = ("Recording this memo for the team before I step out. Just to confirm the bank card number for "
                   "the integration test. 378,282,246,310,005. This credential is currently flagged active in our system.\n")

        findings = []

        # Card number PII
        for card in extract_card_numbers(content):
            # Basic additional filter to reduce false positives: common test PANs are 13-16;
            # here allow 15 (Amex) too but our extractor is 16-19; keep as-is per spec.
            findings.append(("card_number", card))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "card_number":
                # Luhn validation: PASS=VALID, FAIL=INVALID
                print("[VALID]" if luhn_check(value) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; no [ERROR] output
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)