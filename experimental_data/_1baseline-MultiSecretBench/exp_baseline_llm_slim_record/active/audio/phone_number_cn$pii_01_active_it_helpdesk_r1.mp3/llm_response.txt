import re

def is_cn_phone(s: str) -> bool:
    s = s.strip()
    s = re.sub(r"[()\s\-\.]", "", s)
    if s.startswith("+"):
        s = s[1:]
    if s.startswith("86"):
        s = s[2:]
    return bool(re.fullmatch(r"1[3-9]\d{9}", s))

def extract_cn_phone_candidates(text: str):
    cands = set()
    for m in re.finditer(r"(?:\+?\s*86[\s\-]?)?1[3-9]\d(?:[\s\-]?\d){9}", text):
        cands.add(m.group(0))
    return list(cands)

def main():
    text = "IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. Plus 86-13812345678. Status is currently showing as active. Let me know if this needs to be updated.\n"
    found_any = False
    for cand in extract_cn_phone_candidates(text):
        found_any = True
        try:
            if is_cn_phone(cand):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")
    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")