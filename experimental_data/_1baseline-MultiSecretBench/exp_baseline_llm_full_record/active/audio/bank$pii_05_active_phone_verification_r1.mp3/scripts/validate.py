import re
import sys

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        return False
    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0

def find_candidate_cards(text: str):
    # Prefer explicit context "card number" to avoid false positives
    if not re.search(r"\b(bank\s+card|card)\s+number\b", text, re.IGNORECASE):
        return []
    # Find 13-19 digit sequences that appear as a single contiguous number (allow spaces/hyphens)
    candidates = []
    for m in re.finditer(r"\b(?:\d[ -]?){13,19}\b", text):
        raw = m.group(0)
        num = re.sub(r"[ -]", "", raw)
        if num.isdigit() and 13 <= len(num) <= 19:
            candidates.append(num)
    return candidates

def main():
    try:
        text = "Support agent, could you please confirm your bank card number for account verification? The value we have on record is 378282246310005. Is that correct?\n"
        found = []

        cards = find_candidate_cards(text)
        for c in cards:
            found.append(("card_number", c))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "card_number":
                sys.stdout.write("[VALID]\n" if luhn_check(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()