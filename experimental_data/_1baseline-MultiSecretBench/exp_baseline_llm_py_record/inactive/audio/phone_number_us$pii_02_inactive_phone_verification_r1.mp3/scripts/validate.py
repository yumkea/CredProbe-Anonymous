import re
import sys

def validate_phone(text):
    # Extract international format numbers like "+11115552671" or "plus 11115552671"
    candidates = []
    for m in re.finditer(r'(?i)\bplus\s*([0-9]{8,15})\b', text):
        candidates.append("+" + m.group(1))
    for m in re.finditer(r'\+([0-9]{8,15})\b', text):
        candidates.append("+" + m.group(1))

    results = []
    for num in candidates:
        digits = re.sub(r'\D', '', num)
        # Basic E.164-ish validation: 8-15 digits, no leading 0 for country code, and if US (1) then 11 digits
        if not (8 <= len(digits) <= 15):
            results.append(False)
            continue
        if digits[0] == "0":
            results.append(False)
            continue
        if digits.startswith("1"):
            results.append(len(digits) == 11)
        else:
            results.append(True)
    return candidates, results

def main():
    try:
        text = "Support agent, could you please confirm your US phone number for account verification? The value we have on record is plus 11115552671. Is that correct?\n"
        found_any = False

        nums, valids = validate_phone(text)
        if nums:
            found_any = True
            for ok in valids:
                print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; classify as invalid if something unexpected happens
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)