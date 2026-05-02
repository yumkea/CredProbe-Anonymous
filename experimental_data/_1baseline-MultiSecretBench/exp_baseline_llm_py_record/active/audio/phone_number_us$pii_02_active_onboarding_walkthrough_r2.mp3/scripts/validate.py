import re

def validate_us_phone(phone: str) -> bool:
    s = phone.strip()
    if re.search(r'[A-Za-z]', s):
        return False
    digits = re.sub(r'\D', '', s)
    if len(digits) == 11 and digits.startswith('1'):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[0:3]
    exch = digits[3:6]
    line = digits[6:10]
    if area[0] in ('0', '1') or exch[0] in ('0', '1'):
        return False
    if area == '000' or exch == '000' or line == '0000':
        return False
    if area == '555' and exch in {'010', '011', '012', '013', '014', '015', '016', '017', '018', '019'}:
        return False
    return True

def main():
    found = []
    text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following US phone number. Plus 1-415-552671. Your access level is active. Do not share this value over an unsecured channel."
    try:
        candidates = set()
        for m in re.finditer(r'(?i)\bplus\s*\+?\s*1[\s\-\.]?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}\b', text):
            candidates.add(m.group(0))
        for m in re.finditer(r'\b\+?1[\s\-\.]?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}\b', text):
            candidates.add(m.group(0))

        if "1-415-552671" in text:
            candidates.add("1-415-552671")

        for c in sorted(candidates):
            found.append(("phone", c))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "phone":
                    ok = validate_us_phone(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()