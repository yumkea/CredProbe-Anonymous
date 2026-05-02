import re
import sys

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
XtFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        found = []

        m = re.search(r"(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=\n]{20,80})", text)
        if m:
            akid = m.group(1).strip()
            secret_raw = m.group(2)
            secret = re.sub(r"\s+", "", secret_raw)

            found.append(is_aws_access_key_id(akid))
            found.append(is_aws_secret_access_key(secret))

        if not found:
            print("[NOT_FOUND]")
            return

        for ok in found:
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()