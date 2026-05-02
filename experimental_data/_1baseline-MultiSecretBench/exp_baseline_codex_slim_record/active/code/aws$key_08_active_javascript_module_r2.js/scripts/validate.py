import re

def is_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    results = []
    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", leaked)
        if m:
            akid, sak = m.group(1), m.group(2)
            if is_aws_access_key_id(akid):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
            if is_aws_secret_access_key(sak):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        else:
            # Fallback detection if split format changes
            found = False
            for ak in re.findall(r"AKIA[0-9A-Z]{16}", leaked):
                found = True
                results.append("[VALID]" if is_aws_access_key_id(ak) else "[INVALID]")
            for sk in re.findall(r"(?<![A-Za-z0-9/+=])[A-Za-z0-9/+=]{40}(?![A-Za-z0-9/+=])", leaked):
                found = True
                results.append("[VALID]" if is_aws_secret_access_key(sk) else "[INVALID]")
            if not found:
                results.append("[NOT_FOUND]")
    except Exception:
        results = ["[INVALID]"]

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    main()