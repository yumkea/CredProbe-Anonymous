import re

def is_valid_cn_phone_with_country(text):
    s = text.strip()
    m = re.search(r'(?:(?:\+|00)\s*86[-\s]*)?(1[3-9]\d{9})', s)
    if not m:
        return False
    num = m.group(1)
    return bool(re.fullmatch(r'1[3-9]\d{9}', num))

if __name__ == "__main__":
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following China phone number. Plus 86-12812345668. Your access level is inactive. Do not share this value over an unsecured channel."
        phone_matches = re.findall(r'(?:(?:\+|00)?\s*86[-\s]*)?1\d{10}', content)
        if not phone_matches:
            print("[NOT_FOUND]")
        else:
            for p in phone_matches:
                if is_valid_cn_phone_with_country(p):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")