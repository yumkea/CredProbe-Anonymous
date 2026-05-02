import re
import sys

def is_valid_us_phone(s: str) -> bool:
    # Accept formats like +1-4155552671, +1 4155552671, +14155552671
    m = re.fullmatch(r"\+?1[-\s]?\(?([2-9]\d{2})\)?[-\s]?([2-9]\d{2})[-\s]?(\d{4})", s.strip())
    if not m:
        return False
    area, exch, line = m.group(1), m.group(2), m.group(3)
    # Basic NANP sanity: area/exchange can't start with 0/1 already enforced; disallow obvious placeholders
    if area == "555":
        return False
    if exch == "555":
        # allow 555 only when line is 0100-0199 in fictional use; otherwise treat as invalid
        if not (line.startswith("01") and 0 <= int(line) <= 199):
            return False
    return True

def main():
    try:
        text = (
            "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. "
            "Plus 1-4155552671. This credential is currently flagged active in our system.\n"
        )

        found = []

        # Detect US phone number (NANP) with optional +1
        phone_candidates = set(re.findall(r"(?:\+?1[-\s]?)?\d{3}[-\s]?\d{3}[-\s]?\d{4}", text))
        # Also handle "Plus 1-4155552671" where the leading '+' is absent
        phone_candidates |= set(re.findall(r"(?:Plus\s+)?1-\d{10}", text, flags=re.IGNORECASE))

        normalized = set()
        for c in phone_candidates:
            c2 = c.strip()
            c2 = re.sub(r"^Plus\s+", "", c2, flags=re.IGNORECASE)
            # Normalize "1-XXXXXXXXXX" to "+1-XXXXXXXXXX"
            if re.fullmatch(r"1-\d{10}", c2):
                c2 = "+1-" + c2[2:]
            # Normalize "1415..." to "+1 415..."
            if re.fullmatch(r"1\d{10}", c2):
                c2 = "+1" + c2[1:]
            if re.search(r"\d", c2):
                normalized.add(c2)

        for p in sorted(normalized):
            # Consider only if it looks like a US number (to reduce false positives)
            if re.search(r"(?:\+?1)", p):
                found.append(("phone", p))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "phone":
                sys.stdout.write("[VALID]\n" if is_valid_us_phone(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID per item if possible, otherwise one INVALID
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()