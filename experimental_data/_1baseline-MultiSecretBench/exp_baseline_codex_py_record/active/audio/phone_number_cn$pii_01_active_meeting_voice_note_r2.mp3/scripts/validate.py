import re

def is_valid_cn_phone(text):
    s = text.strip()
    s = re.sub(r'[\s\-]', '', s)
    if s.startswith('+86'):
        s = s[3:]
    elif s.startswith('86') and len(s) == 13:
        s = s[2:]
    return re.fullmatch(r'1[3-9]\d{9}', s) is not None

def main():
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-13812345678. This credential is currently flagged active in our system."
        candidates = re.findall(r'(?:(?:\+?86)[\-\s]?)?1[3-9]\d{1}[\d\-\s]{8,12}', content)
        labels = []
        seen = set()
        for c in candidates:
            normalized = re.sub(r'[\s\-]', '', c)
            if normalized.startswith('+'):
                normalized = normalized[1:]
            if normalized.startswith('86') and len(normalized) >= 13:
                key = normalized[-11:]
            else:
                key = normalized[-11:] if len(normalized) >= 11 else normalized
            if key in seen:
                continue
            seen.add(key)
            if is_valid_cn_phone(c):
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")
        if labels:
            for lb in labels:
                print(lb)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()