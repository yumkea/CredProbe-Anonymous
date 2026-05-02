import re

def is_valid_cn_phone(text):
    m = re.search(r'(?:\+?86[-\s]?)?(1[3-9]\d{9})', text)
    if not m:
        return False
    num = m.group(1)
    return len(num) == 11 and num.startswith('1')

if __name__ == "__main__":
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following China phone number. Plus 86-13812345678. Your access level is active. Do not share this value over an unsecured channel."
        found = False

        phone_match = re.search(r'(?:\+?86[-\s]?)?(1[3-9]\d{9})', content)
        if phone_match:
            found = True
            print("[VALID]" if is_valid_cn_phone(content) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")