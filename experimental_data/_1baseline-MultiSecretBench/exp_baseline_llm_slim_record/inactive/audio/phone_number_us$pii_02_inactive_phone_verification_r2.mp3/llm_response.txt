import re

def is_us_phone(s: str) -> bool:
    # Accept common US formats; also reject known fictitious 555-01xx and obvious placeholders like 111 area code
    m = re.search(r'(?<!\d)(?:\+?1[\s\-\.]*)?(?:\(?(\d{3})\)?[\s\-\.]*)?(\d{3})[\s\-\.]*(\d{4})(?!\d)', s)
    if not m:
        return False
    area = m.group(1)
    exch = m.group(2)
    line = m.group(3)
    if area is None:
        return False
    # NANP basic constraints (lightweight)
    if area[0] in "01" or exch[0] in "01":
        return False
    # 555-0100 through 555-0199 are reserved for fiction (treat invalid for "format/realism" check)
    if exch == "555" and line.startswith("01"):
        return False
    return True

def main():
    text = "Verification Officer. As part of our security check, I will read back the U.S. phone number. Plus 1-111-555-2671. Please confirm this matches your records. The account is currently inactive."
    candidates = set()
    for m in re.finditer(r'(?<!\d)(?:\+1[\s\-\.]*)?\d{3}[\s\-\.]*\d{3}[\s\-\.]*\d{4}(?!\d)', text):
        candidates.add(m.group(0))

    if not candidates:
        print("[NOT_FOUND]")
        return

    # Validate each detected PII (phone)
    for c in sorted(candidates):
        try:
            if is_us_phone(c):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not raise; output a conservative invalid for any unexpected issues
        print("[INVALID]")