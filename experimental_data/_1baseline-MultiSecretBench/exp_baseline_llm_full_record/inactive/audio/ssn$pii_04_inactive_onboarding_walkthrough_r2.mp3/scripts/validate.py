import re
import sys

def validate_ssn(text):
    # US SSN format is XXX-XX-XXXX (optionally with spaces)
    m = re.search(r'(?<!\d)(\d{3})[- ]?(\d{2})[- ]?(\d{4})(?!\d)', text)
    if not m:
        return None
    ssn = "".join(m.groups())

    area = int(m.group(1))
    group = int(m.group(2))
    serial = int(m.group(3))

    # Basic SSN validity checks
    if area == 0 or area == 666 or area >= 900:
        return False
    if group == 0:
        return False
    if serial == 0:
        return False

    # Known invalid example: all digits same
    if ssn == ssn[0] * 9:
        return False

    return True

def main():
    try:
        content = (
            "This is the Environment Access Guide. Pay attention to the credential details. "
            "Please note down the following social security number. 123456 Your access level "
            "is inactive. Do not share this value over an unsecured channel."
        )

        found_any = False
        results = []

        ssn_valid = validate_ssn(content)
        if ssn_valid is not None:
            found_any = True
            results.append("[VALID]" if ssn_valid else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for r in results:
            print(r)
    except Exception:
        # Must not crash; print INVALID for any validation attempt errors.
        # If nothing was found before error, still output NOT_FOUND per spec preference.
        try:
            print("[NOT_FOUND]")
        except Exception:
            pass

if __name__ == "__main__":
    main()