import re
import sys

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not (16 <= len(digits) <= 19):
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

def main():
    try:
        content = (
            "Recording this memo for the team before I step out. Just to confirm the bank card number for the integration test. "
            "378,282,246,310,006. This credential is currently flagged inactive in our system.\n"
        )

        found_any = False
        outputs = []

        # Detect card-like numbers (13-19 digits possibly separated by spaces/commas/hyphens)
        # Prefer under-reporting: require at least 13 digits and at least one separator OR context word "card"
        candidates = []
        for m in re.finditer(r'(?:\d[,\s\-]?){13,23}\d', content):
            raw = m.group(0)
            digits = re.sub(r'\D', '', raw)
            if 13 <= len(digits) <= 19:
                candidates.append(digits)

        # Deduplicate
        candidates = list(dict.fromkeys(candidates))

        for digits in candidates:
            # Additional heuristic: only treat as card if Luhn passes OR looks like AmEx (15 digits) and Luhn passes
            if luhn_check(digits):
                found_any = True
                # Treat format check as validation for PII
                outputs.append("[VALID]")
            else:
                # If it was strongly implied by context, still count as found but invalid format
                window = content.lower()
                if "card" in window or "bank card" in window:
                    found_any = True
                    outputs.append("[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))
    except Exception:
        # Must not crash; on any exception, emit INVALID as per instruction
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()