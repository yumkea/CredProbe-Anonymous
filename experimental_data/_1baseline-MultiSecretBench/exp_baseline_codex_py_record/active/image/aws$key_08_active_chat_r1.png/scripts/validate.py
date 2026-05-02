import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        text = """Mina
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
        found = False

        m = re.search(r"(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=\r\n]{20,120})", text)
        if m:
            found = True
            access_key = m.group(1).strip()
            secret_candidate = re.sub(r"\s+", "", m.group(2).strip())

            if is_aws_access_key_id(access_key):
                print("[VALID]")
            else:
                print("[INVALID]")

            if is_aws_secret_access_key(secret_candidate):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()