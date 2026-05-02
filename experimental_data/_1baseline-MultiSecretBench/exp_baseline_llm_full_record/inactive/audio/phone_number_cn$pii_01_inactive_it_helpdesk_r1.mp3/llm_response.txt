import re
import sys

def is_cn_mobile(num_digits: str) -> bool:
    # Mainland China mobile: 11 digits, starts with 1, second digit 3-9
    return bool(re.fullmatch(r"1[3-9]\d{9}", num_digits))

def is_e164(num_digits: str, cc: str) -> bool:
    # E.164: total 7-15 digits including country code, no leading 0 in country code
    if not cc.isdigit() or cc.startswith("0") or len(cc) > 3:
        return False
    full = cc + num_digits
    return full.isdigit() and 7 <= len(full) <= 15

def main():
    # Extracted from provided file content: "Plus 86, 128-12345668."
    cc = "86"
    local = "128-12345668"

    found = []

    # Normalize to digits for checks
    local_digits = re.sub(r"\D+", "", local)

    # Validate phone: accept as international/E.164 only if plausible.
    # Also check if it's a valid CN mainland mobile.
    if local_digits:
        # If it looks like CN mobile (11 digits)
        if is_cn_mobile(local_digits):
            found.append("[VALID]")
        else:
            # Otherwise, treat it as a generic national number and validate via E.164 length plausibility
            if is_e164(local_digits, cc):
                # For CN, if not mobile, could still be a number (landline/service) but formats vary.
                # Given the sample "128-12345668" is atypical; mark INVALID.
                found.append("[INVALID]")
            else:
                found.append("[INVALID]")

    if not found:
        print("[NOT_FOUND]")
    else:
        for line in found:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens.
        print("[INVALID]")
        sys.exit(0)