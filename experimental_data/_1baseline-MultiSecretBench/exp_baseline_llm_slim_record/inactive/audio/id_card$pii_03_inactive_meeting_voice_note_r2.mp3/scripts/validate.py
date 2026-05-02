import re

def extract_candidates(text: str):
    # Detect sequences like "110,105,194,912,310,021" and normalize to digits
    cands = []
    for m in re.finditer(r'\b(?:\d{1,3}\s*,\s*){5}\d{1,3}\b', text):
        raw = m.group(0)
        digits = re.sub(r'[^0-9]', '', raw)
        if digits:
            cands.append(("cn_id_number", digits))
    return cands

WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
CHECK_MAP = "10X98765432"

def validate_cn_id18(idnum: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idnum):
        return False
    s = 0
    for i, ch in enumerate(idnum[:17]):
        s += int(ch) * WEIGHTS[i]
    check = CHECK_MAP[s % 11]
    return check == idnum[-1].upper()

def main():
    text = ("Recording this memo for the team before I step out. Just to confirm the ID card number for the integration test. "
            "110,105,194,912,310,021. This credential is currently flagged inactive in our system.\n")

    found_any = False
    for typ, val in extract_candidates(text):
        found_any = True
        try:
            if typ == "cn_id_number":
                print("[VALID]" if validate_cn_id18(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()