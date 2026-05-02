import re
import sys

def is_valid_us_phone(text: str) -> bool:
    # Accept common US format with country code +1 and separators
    # Example: +1-111-555-2671
    m = re.fullmatch(r"\+?1[\s\-\.]?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}", text.strip())
    return m is not None

def main():
    try:
        content = ("This is the Environment Access Guide. Pay attention to the credential details. "
                   "Please note down the following US phone number. Plus 1-111-555-2671. "
                   "Your access level is inactive. Do not share this value over an unsecured channel.\n")
        # Extract phone number candidates (lenient)
        phone_candidates = set()

        # Explicit "Plus " pattern from text
        for m in re.finditer(r"\bPlus\s+(\+?1[\s\-\.]?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4})\b", content, flags=re.IGNORECASE):
            phone_candidates.add(m.group(1))

        # Generic +1 / 1-xxx-xxx-xxxx pattern
        for m in re.finditer(r"(\+?1[\s\-\.]?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4})", content):
            phone_candidates.add(m.group(1))

        if not phone_candidates:
            print("[NOT_FOUND]")
            return

        for ph in sorted(phone_candidates):
            try:
                if is_valid_us_phone(ph):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()