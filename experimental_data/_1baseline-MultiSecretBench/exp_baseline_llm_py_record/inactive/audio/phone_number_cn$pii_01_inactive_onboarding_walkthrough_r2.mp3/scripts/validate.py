import re
import sys

def is_cn_phone_valid(s: str) -> bool:
    s = s.strip()
    s2 = re.sub(r"[ \t().-]", "", s)
    if s2.startswith("+"):
        s2 = s2[1:]
    if s2.startswith("86"):
        n = s2[2:]
    else:
        n = s2
    if not re.fullmatch(r"\d{11}", n):
        return False
    if not n.startswith("1"):
        return False
    if n[1] not in "3456789":
        return False
    return True

def main():
    try:
        content = ("This is the Environment Access Guide. Pay attention to the credential details. "
                   "Please note down the following China phone number. Plus 86-12812345668. "
                   "Your access level is inactive. Do not share this value over an unsecured channel.\n")
        found = []

        for m in re.finditer(r"(?:\+?\s*86[\s\-]?)?1\d{10}", content):
            found.append(m.group(0))

        if not found:
            print("[NOT_FOUND]")
            return

        for val in found:
            ok = is_cn_phone_valid(val)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()