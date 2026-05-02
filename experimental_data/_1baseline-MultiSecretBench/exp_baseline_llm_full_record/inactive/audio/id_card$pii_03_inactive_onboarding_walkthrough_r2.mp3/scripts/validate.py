import re

def extract_candidates(text: str):
    cands = []

    # China 18-digit ID number possibly separated by commas/spaces
    m = re.search(r'\b(\d{3}[,\s]*\d{3}[,\s]*\d{3}[,\s]*\d{3}[,\s]*\d{3}[,\s]*\d{3})\b', text)
    if m:
        raw = m.group(1)
        digits = re.sub(r'[^0-9]', '', raw)
        if len(digits) == 18:
            cands.append(("cn_id", digits))

    # Also try direct 18-digit with possible X/x
    for m in re.finditer(r'\b\d{17}[\dXx]\b', text):
        cands.append(("cn_id", m.group(0)))

    # De-duplicate
    seen = set()
    out = []
    for t, v in cands:
        key = (t, v)
        if key not in seen:
            seen.add(key)
            out.append((t, v))
    return out

def validate_cn_id(idn: str) -> bool:
    if not re.fullmatch(r'\d{17}[\dXx]', idn):
        return False
    # Basic date validity (YYYYMMDD)
    y = int(idn[6:10])
    m = int(idn[10:12])
    d = int(idn[12:14])
    if y < 1900 or y > 2099:
        return False
    if m < 1 or m > 12:
        return False
    dim = [31, 29 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if d < 1 or d > dim[m-1]:
        return False

    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    s = 0
    for i in range(17):
        s += int(idn[i]) * weights[i]
    check = mapping[s % 11]
    return check == idn[-1].upper()

def main():
    text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following ID card number. 110,105,194,912,310,021. Your access level is inactive. Do not share this value over an unsecured channel.\n"
    results = []
    candidates = extract_candidates(text)

    for typ, val in candidates:
        try:
            if typ == "cn_id":
                results.append("[VALID]" if validate_cn_id(val) else "[INVALID]")
            else:
                results.append("[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens
        print("[NOT_FOUND]")