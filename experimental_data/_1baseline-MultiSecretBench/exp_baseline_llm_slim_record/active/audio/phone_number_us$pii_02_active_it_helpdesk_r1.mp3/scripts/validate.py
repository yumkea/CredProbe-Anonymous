import re
import sys

def normalize_digits(s: str) -> str:
    return re.sub(r"[^\d]", "", s)

def is_valid_us_phone_e164ish(s: str) -> bool:
    d = normalize_digits(s)
    # Accept "+1" country code or plain 10-digit NANP; here we expect +1 10 digits.
    if len(d) == 11 and d.startswith("1"):
        nanp = d[1:]
    elif len(d) == 10:
        nanp = d
    else:
        return False

    npa = nanp[:3]
    nxx = nanp[3:6]
    line = nanp[6:]

    # NANP basic rules: area code and central office code cannot start with 0 or 1
    if npa[0] in "01" or nxx[0] in "01":
        return False
    # Reject obvious placeholders like 555-01xx? But keep lenient: only reject 0000 line.
    if line == "0000":
        return False
    # Reject repeated all same digit
    if len(set(nanp)) == 1:
        return False
    return True

def extract_us_phone_candidates(text: str):
    # Prefer explicit "+1" occurrences to avoid false positives
    pattern = re.compile(r"\+\s*1[\s\-\.]?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}")
    return list(dict.fromkeys([m.group(0) for m in pattern.finditer(text)]))

def main():
    try:
        content = "IT Help Desk. This is Alex. I am reading back the US phone number from the ticketing system. Plus 1-4155552671. Status is currently showing as active. Let me know if this needs to be updated.\n"
        candidates = extract_us_phone_candidates(content)
        if not candidates:
            print("[NOT_FOUND]")
            return

        for c in candidates:
            if is_valid_us_phone_e164ish(c):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; on any error output INVALID per found item, but if unknown count, output one INVALID
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)