import re

def is_valid_cn_or_international_phone(text):
    s = re.sub(r'[\s\-\(\)]', '', text)
    if s.startswith('+'):
        digits = s[1:]
        if not digits.isdigit():
            return False
        if digits.startswith('86') and len(digits) == 13:
            cn = digits[2:]
            return re.fullmatch(r'1[3-9]\d{9}', cn) is not None
        return 8 <= len(digits) <= 15
    if s.isdigit():
        if len(s) == 11 and re.fullmatch(r'1[3-9]\d{9}', s):
            return True
        return 8 <= len(s) <= 15
    return False

if __name__ == "__main__":
    try:
        detections = ["+8613812345678"]
        if not detections:
            print("[NOT_FOUND]")
        else:
            for v in detections:
                if is_valid_cn_or_international_phone(v):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")