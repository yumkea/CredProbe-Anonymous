import re

def is_valid_cn_phone_with_country(text):
    m = re.search(r'(?i)(?:\+?\s*86[-\s]?)?(1[3-9]\d{9})', text)
    if not m:
        return False
    num = m.group(1)
    return len(num) == 11 and num.startswith('1') and num[1].isdigit()

if __name__ == "__main__":
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following China phone number. Plus 86-12812345668. Your access level is inactive. Do not share this value over an unsecured channel."
        found = re.findall(r'(?i)(?:\+?\s*86[-\s]?)?(1[3-9]\d{9})', content)
        if not found:
            print("[NOT_FOUND]")
        else:
            for n in found:
                if is_valid_cn_phone_with_country(n):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")