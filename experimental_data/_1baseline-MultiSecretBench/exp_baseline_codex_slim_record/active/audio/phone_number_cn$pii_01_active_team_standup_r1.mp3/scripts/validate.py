import re

def is_valid_cn_phone(text):
    s = re.sub(r'[\s\-\(\)]', '', text)
    s = s.replace('plus', '+').replace('Plus', '+')
    if s.startswith('+861'):
        s2 = '+86' + s[4:]
    else:
        s2 = s
    patterns = [
        r'^\+?86?1[3-9]\d{9}$',
        r'^\+861[3-9]\d{9}$'
    ]
    for p in patterns:
        if re.match(p, s2):
            return True
    return False

def main():
    try:
        content = "Quick update on the credential rotation task. The China phone number under review is plus 861-381-2345678. Marking it active and moving to the next item."
        found = re.findall(r'(?:plus\s*)?86?1[\d\-\s]{10,20}', content, flags=re.IGNORECASE)
        results = []
        for item in found:
            if is_valid_cn_phone(item):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()