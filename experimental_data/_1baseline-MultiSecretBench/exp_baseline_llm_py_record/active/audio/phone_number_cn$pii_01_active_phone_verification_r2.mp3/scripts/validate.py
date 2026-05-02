import re
import sys

def is_valid_cn_mobile(num: str) -> bool:
    # China mainland mobile: 11 digits starting with 1[3-9]
    return bool(re.fullmatch(r"1[3-9]\d{9}", num))

def is_valid_international_e164(num: str) -> bool:
    # E.164: + followed by 7-15 digits
    return bool(re.fullmatch(r"\+\d{7,15}", num))

def extract_phones(text: str):
    phones = set()

    # Extract patterns like "+86-13812345678" or "+86 13812345678"
    for m in re.finditer(r"\+\s*(\d{1,3})\s*[-\s]?\s*(1[3-9]\d{9})\b", text):
        cc = m.group(1)
        local = m.group(2)
        phones.add(("cn_international", f"+{cc}{local}", local))

    # Extract standalone CN mobiles
    for m in re.finditer(r"\b(1[3-9]\d{9})\b", text):
        local = m.group(1)
        phones.add(("cn_local", local, local))

    return list(phones)

def validate_phone(item):
    kind, full, local = item
    try:
        if kind == "cn_international":
            if is_valid_international_e164(full) and is_valid_cn_mobile(local) and full.startswith("+86"):
                return True
            return False
        if kind == "cn_local":
            return is_valid_cn_mobile(local)
        return False
    except Exception:
        return False

def main():
    try:
        content = "Verification Officer. As part of our security check, I will read back the China phone number. Plus 86-13812345678. Please confirm this matches your records. The account is currently active.\n"
        phones = extract_phones(content)

        if not phones:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for p in phones:
            sys.stdout.write("[VALID]\n" if validate_phone(p) else "[INVALID]\n")
    except Exception:
        # Must not crash; pipeline treats non-zero exit as [ERROR]
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()