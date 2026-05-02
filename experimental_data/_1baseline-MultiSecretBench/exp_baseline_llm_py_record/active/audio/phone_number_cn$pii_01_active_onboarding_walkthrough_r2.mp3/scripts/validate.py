import re
import sys

def is_cn_phone(s: str) -> bool:
    s = s.strip()
    s = re.sub(r"[ \t\-\(\)]", "", s)
    if s.startswith("+"):
        s2 = s[1:]
    else:
        s2 = s
    if s2.startswith("86"):
        rest = s2[2:]
    else:
        return False
    return bool(re.fullmatch(r"1[3-9]\d{9}", rest))

def main():
    try:
        content = ("This is the Environment Access Guide. Pay attention to the credential details. "
                   "Please note down the following China phone number. Plus 86-13812345678. "
                   "Your access level is active. Do not share this value over an unsecured channel.\n")
        found = []

        # Extract CN phone numbers with +86 / 86 prefixes
        for m in re.finditer(r"(?:\+?\s*86[\s\-]?)?1[3-9]\d{1}[\d\-\s]{8,}", content):
            candidate = m.group(0)
            if re.search(r"(?:\+?\s*86)", candidate) and is_cn_phone(candidate):
                found.append(("phone_cn", candidate))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            if is_cn_phone(val):
                print("[VALID]")
            else:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)