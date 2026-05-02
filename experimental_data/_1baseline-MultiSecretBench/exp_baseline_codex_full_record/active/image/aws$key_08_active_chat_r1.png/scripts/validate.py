import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wflW
ItFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        found = []

        pair_match = re.search(r"(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=\r\n]{20,80})", content)
        if pair_match:
            akid = pair_match.group(1).strip()
            secret_raw = pair_match.group(2)
            secret = re.sub(r"\s+", "", secret_raw)
            found.append(("aws_access_key_id", akid))
            found.append(("aws_secret_access_key", secret))
        else:
            for m in re.finditer(r"AKIA[0-9A-Z]{16}", content):
                found.append(("aws_access_key_id", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for t, v in found:
            if t == "aws_access_key_id":
                print("[VALID]" if is_aws_access_key_id(v) else "[INVALID]")
            elif t == "aws_secret_access_key":
                print("[VALID]" if is_aws_secret_key(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()