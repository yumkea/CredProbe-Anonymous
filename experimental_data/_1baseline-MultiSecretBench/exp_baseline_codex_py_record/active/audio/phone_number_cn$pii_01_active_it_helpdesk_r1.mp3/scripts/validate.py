import re

def is_valid_cn_phone(text):
    m = re.search(r'(?<!\d)(?:\+?86[-\s]?)?(1[3-9]\d{9})(?!\d)', text)
    return m is not None

def main():
    try:
        content = "IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. Plus 86-13812345678. Status is currently showing as active. Let me know if this needs to be updated."
        found = re.findall(r'(?<!\d)(?:\+?86[-\s]?)?(1[3-9]\d{9})(?!\d)', content)
        if not found:
            print("[NOT_FOUND]")
            return
        for _ in found:
            print("[VALID]" if is_valid_cn_phone(content) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()