import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v or "") is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9+/]{40}", v or "") is not None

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
            if ":" in item:
                akid, secret = item.split(":", 1)
                found.append((akid, secret))
            else:
                found.append((item, ""))

        if not found:
            print("[NOT_FOUND]")
            return

        for akid, secret in found:
            ak_ok = is_aws_access_key_id(akid)
            sk_ok = is_aws_secret_access_key(secret)
            if ak_ok and sk_ok:
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()