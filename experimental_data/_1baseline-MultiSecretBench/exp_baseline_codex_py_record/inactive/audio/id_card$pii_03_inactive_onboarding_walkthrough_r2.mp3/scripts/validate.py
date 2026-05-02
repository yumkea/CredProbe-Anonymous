import re

def is_cn_id(s):
    s = s.replace(",", "").replace(" ", "").strip()
    if not re.fullmatch(r"\d{17}[\dXx]", s):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = sum(int(s[i]) * weights[i] for i in range(17))
    return check_map[total % 11] == s[-1].upper()

def main():
    try:
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following ID card number. 110,105,194,912,310,021. Your access level is inactive. Do not share this value over an unsecured channel."
        candidates = re.findall(r"\d[\d,\s]{10,}\d", text)
        results = []
        for c in candidates:
            normalized = re.sub(r"[,\s]", "", c)
            if len(normalized) == 18:
                if is_cn_id(normalized):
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