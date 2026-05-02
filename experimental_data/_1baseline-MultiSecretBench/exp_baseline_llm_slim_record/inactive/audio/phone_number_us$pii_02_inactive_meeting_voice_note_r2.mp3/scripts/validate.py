import re
import sys

def is_us_phone(s: str) -> bool:
    s = s.strip()
    m = re.fullmatch(r"\+?1[-\s\.]?\(?([2-9]\d{2})\)?[-\s\.]?([2-9]\d{2})[-\s\.]?(\d{4})", s)
    if not m:
        return False
    area, exch, line = m.group(1), m.group(2), m.group(3)
    if area in ("000", "911") or exch in ("000", "911") or line == "0000":
        return False
    if area[1:] == "11" or exch[1:] == "11":
        return False
    return True

def main():
    # Extracted from provided file content: "Plus 1-111-555-2671."
    phone = "+1-111-555-2671"

    findings = []
    if re.search(r"\d", phone):
        findings.append(("phone", phone))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "phone":
                print("[VALID]" if is_us_phone(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)