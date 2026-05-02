import re
import sys

def is_valid_us_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)

    if area == "000" or group == "00" or serial == "0000":
        return False
    if area == "666":
        return False
    if 900 <= int(area) <= 999:
        return False
    return True

def main():
    try:
        text = (
            "Recording this memo for the team before I step out. Just to confirm the social security number for the integration test. "
            "457-55-3462. This credential is currently flagged active in our system.\n"
        )

        found = []

        ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
        for ssn in ssns:
            found.append(("ssn", ssn))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            if kind == "ssn":
                sys.stdout.write("[VALID]\n" if is_valid_us_ssn(value) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()