import re
import sys

def is_china_id18(s: str) -> bool:
    s = s.strip().upper()
    if not re.fullmatch(r"\d{17}[\dX]", s):
        return False
    # Basic date plausibility check (YYYYMMDD)
    y = int(s[6:10])
    m = int(s[10:12])
    d = int(s[12:14])
    if y < 1900 or y > 2099:
        return False
    if m < 1 or m > 12:
        return False
    if d < 1 or d > 31:
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = sum(int(s[i]) * weights[i] for i in range(17))
    check = mapping[total % 11]
    return s[-1] == check

def main():
    try:
        content = """IT Help Desk. This is Alex. I am reading back the ID card number from the ticketing system. 110,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,000,0
"""
        # Extract potential long digit sequences (allow commas/spaces), then normalize.
        candidates = []
        for m in re.finditer(r"(?<!\d)(?:\d[\d,\s]{15,}\d)(?!\d)", content):
            raw = m.group(0)
            digits = re.sub(r"[^\dXx]", "", raw)
            if digits:
                candidates.append(digits)

        # Also capture any standalone 18-digit China ID pattern present
        for m in re.finditer(r"(?<!\d)\d{17}[\dXx](?!\d)", content):
            candidates.append(m.group(0))

        seen = set()
        results = []

        for cand in candidates:
            if cand in seen:
                continue
            seen.add(cand)

            # Validate as China 18-digit ID only if exact length 18
            if len(cand) == 18:
                results.append("[VALID]" if is_china_id18(cand) else "[INVALID]")
            else:
                # Not a valid ID number format (very long numeric string)
                results.append("[INVALID]")

        if not results:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(results) + "\n")
    except Exception:
        # Must not crash; treat as invalid validation attempt if something went wrong
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()