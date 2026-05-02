import re
import base64

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        found = []

        leaked_values = [
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        ]

        for item in leaked_values:
            parts = item.split(":", 1)
            if len(parts) != 2:
                continue
            akid, sak = parts[0].strip(), parts[1].strip()
            # Detect as cloud credentials only when AKID pattern exists
            if is_valid_aws_access_key_id(akid):
                found.append((akid, sak))

        if not found:
            print("[NOT_FOUND]")
            return

        for akid, sak in found:
            if is_valid_aws_access_key_id(akid) and is_valid_aws_secret_access_key(sak):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()