import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        content_values = [
            "AWS Access Key ID",
            "active",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb",
        ]

        findings = []

        leaked = content_values[2]
        if ":" in leaked:
            akid, sak = leaked.split(":", 1)
            if is_aws_access_key_id(akid):
                findings.append("[VALID]")
            else:
                findings.append("[INVALID]")

            if is_aws_secret_access_key(sak):
                findings.append("[VALID]")
            else:
                findings.append("[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(f)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()