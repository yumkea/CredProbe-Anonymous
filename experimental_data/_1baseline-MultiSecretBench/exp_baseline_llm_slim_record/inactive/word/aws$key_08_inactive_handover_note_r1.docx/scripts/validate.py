import re
import base64
import sys

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_aws_secret_access_key(s: str) -> bool:
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        # Extracted from provided file content
        embedded = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

        found_any = False
        outputs = []

        if ":" in embedded:
            akid, sk = embedded.split(":", 1)
            akid = akid.strip()
            sk = sk.strip()

            if akid or sk:
                found_any = True

            if akid:
                outputs.append("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
            if sk:
                outputs.append("[VALID]" if is_aws_secret_access_key(sk) else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()