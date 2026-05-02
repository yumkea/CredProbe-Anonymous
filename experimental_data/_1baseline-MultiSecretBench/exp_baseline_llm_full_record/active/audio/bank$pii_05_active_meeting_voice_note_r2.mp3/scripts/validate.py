import re
import sys

def luhn_check(number: str) -> bool:
    if not number.isdigit() or not (13 <= len(number) <= 19):
        return False
    total = 0
    parity = len(number) % 2
    for i, ch in enumerate(number):
        d = ord(ch) - 48
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def extract_card_numbers(text: str):
    # Capture digit sequences that may include spaces/commas/hyphens
    candidates = []
    for m in re.finditer(r'(?<!\d)(?:\d[\d,\s-]{10,}\d)(?!\d)', text):
        raw = m.group(0)
        digits = re.sub(r'\D', '', raw)
        if 13 <= len(digits) <= 19:
            candidates.append(digits)
    # De-duplicate while preserving order
    seen = set()
    uniq = []
    for d in candidates:
        if d not in seen:
            seen.add(d)
            uniq.append(d)
    return uniq

def main():
    try:
        content = (
            "Recording this memo for the team before I step out. Just to confirm the bank card number for the integration test. "
            "378,282,246,310,005. This credential is currently flagged active in our system."
        )

        findings = []

        # PII: Card numbers
        for card in extract_card_numbers(content):
            findings.append(("card_number", card))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "card_number":
                print("[VALID]" if luhn_check(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid per requirement
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()