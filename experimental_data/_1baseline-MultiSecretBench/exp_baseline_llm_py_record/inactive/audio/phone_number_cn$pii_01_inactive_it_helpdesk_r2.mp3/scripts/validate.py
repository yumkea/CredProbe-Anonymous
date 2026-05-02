import re
import sys

def is_valid_cn_or_international_phone(s: str) -> bool:
    s = s.strip()
    # E.164-ish: + followed by 8-15 digits
    if re.fullmatch(r"\+\d{8,15}", s):
        return True
    # China mainland mobile: 1[3-9] + 9 digits
    if re.fullmatch(r"1[3-9]\d{9}", s):
        return True
    return False

def main():
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 8612812345668. Current classification in the portal is inactive. Please rotate after confirming.\n"
        found = []

        # Detect explicit "plus <digits>" phone phrasing (as in the file)
        for m in re.finditer(r"\bplus\s+(\d{8,15})\b", text, flags=re.IGNORECASE):
            digits = m.group(1)
            found.append("+" + digits)

        # Also detect any explicit +<digits> occurrences (if present)
        for m in re.finditer(r"(\+\d{8,15})", text):
            found.append(m.group(1))

        # De-dup while preserving order
        seen = set()
        dedup = []
        for v in found:
            if v not in seen:
                seen.add(v)
                dedup.append(v)

        if not dedup:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for phone in dedup:
            if is_valid_cn_or_international_phone(phone):
                sys.stdout.write("[VALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()