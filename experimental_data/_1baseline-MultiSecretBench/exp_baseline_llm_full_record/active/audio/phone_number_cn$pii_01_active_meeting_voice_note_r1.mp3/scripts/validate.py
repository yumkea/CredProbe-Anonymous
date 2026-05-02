import re
import sys

def is_international_phone(s: str) -> bool:
    s = s.strip()
    s_norm = re.sub(r"[()\s.-]", "", s)
    if not s_norm.startswith("+"):
        return False
    digits = s_norm[1:]
    if not digits.isdigit():
        return False
    if not (8 <= len(digits) <= 15):
        return False
    return True

def is_china_mobile(s: str) -> bool:
    s = s.strip()
    s_norm = re.sub(r"[()\s.-]", "", s)
    if s_norm.startswith("+"):
        s_norm = s_norm[1:]
    if s_norm.startswith("86"):
        s_norm = s_norm[2:]
    return re.fullmatch(r"1[3-9]\d{9}", s_norm) is not None

def extract_phone_candidates(text: str):
    cands = set()
    for m in re.finditer(r"\bplus\s*(\d[\d\s().-]{6,}\d)\b", text, flags=re.IGNORECASE):
        cands.add("+" + m.group(1).strip())
    for m in re.finditer(r"(\+\d[\d\s().-]{6,}\d)", text):
        cands.add(m.group(1).strip())
    return list(cands)

def main():
    try:
        text = ("Leaving a quick voicenote before the handoff call. The China phone number we need to verify for this "
                "sprint is plus 861-381-2345678. Please confirm the value matches and mark it as active in the tracker.\n")
        phones = extract_phone_candidates(text)

        if not phones:
            print("[NOT_FOUND]")
            return

        for p in phones:
            if is_international_phone(p) and is_china_mobile(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; treat any unexpected issue as invalid findings
        try:
            # If something was found but validation failed due to error, emit INVALID once
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)