import re
import sys

def is_valid_us_phone(s: str) -> bool:
    s = s.strip()
    m = re.fullmatch(r"\+?1[-\s\.]?\(?(\d{3})\)?[-\s\.]?(\d{3})[-\s\.]?(\d{4})", s)
    if not m:
        return False
    area = m.group(1)
    exch = m.group(2)
    line = m.group(3)
    if area[0] in "01":
        return False
    if exch[0] in "01":
        return False
    if area == "555" or exch == "555":
        return False
    if line == "0000":
        return False
    return True

def main():
    try:
        text = ("This is the Environment Access Guide. Pay attention to the credential details. "
                "Please note down the following US phone number. Plus 1-111-555-2671. "
                "Your access level is inactive. Do not share this value over an unsecured channel.\n")

        found = []

        # US phone number detection (be lenient in finding, strict in validation)
        candidates = set()

        # Match explicit "+1-xxx-xxx-xxxx" style
        for m in re.finditer(r"\+1[-\s\.]?\(?\d{3}\)?[-\s\.]?\d{3}[-\s\.]?\d{4}", text):
            candidates.add(m.group(0))

        # Match "Plus 1-xxx-xxx-xxxx" style where '+' may be absent
        for m in re.finditer(r"\b(?:Plus\s+)?1[-\s\.]?\(?\d{3}\)?[-\s\.]?\d{3}[-\s\.]?\d{4}\b", text, flags=re.IGNORECASE):
            candidates.add(m.group(0).replace("Plus ", "").replace("plus ", "").strip())

        for c in candidates:
            found.append(("phone", c))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            try:
                if typ == "phone":
                    if is_valid_us_phone(val):
                        sys.stdout.write("[VALID]\n")
                    else:
                        sys.stdout.write("[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()