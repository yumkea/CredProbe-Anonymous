import re

def is_valid_cn_phone(text):
    m = re.search(r'(\+?86[-\s]?)?(1[3-9]\d{9})', text)
    return m is not None

if __name__ == "__main__":
    try:
        content = "Verification Officer. As part of our security check, I will read back the China phone number. Plus 86-13812345678. Please confirm this matches your records. The account is currently active."
        found = False

        if is_valid_cn_phone(content):
            found = True
            print("[VALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")