import re

def is_valid_cn_phone(text):
    s = text.strip()
    s = s.replace("Plus", "").replace("plus", "").strip()
    s = s.replace(" ", "").replace("-", "")
    if s.startswith("+86"):
        num = s[3:]
    elif s.startswith("86") and len(s) > 11:
        num = s[2:]
    else:
        num = s
    return bool(re.fullmatch(r"1[3-9]\d{9}", num))

def main():
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following China phone number. Plus 86-13812345678. Your access level is active. Do not share this value over an unsecured channel."
        phone_matches = re.findall(r"(?:\+?\s*86[-\s]*)?1[3-9]\d{9}", content)
        if not phone_matches:
            m2 = re.search(r"Plus\s*86-\d{11}", content, re.IGNORECASE)
            if m2:
                phone_matches = [m2.group(0)]
        if not phone_matches:
            print("[NOT_FOUND]")
            return
        for p in phone_matches:
            if is_valid_cn_phone(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()