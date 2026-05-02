import re

def is_aws_access_key_id(s: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s: str) -> bool:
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
        results = []

        m = re.search(r"(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=\r\n]{20,80})", text)
        if m:
            akid = m.group(1).strip()
            secret_raw = m.group(2)
            secret = re.sub(r"\s+", "", secret_raw)

            results.append("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
            results.append("[VALID]" if is_aws_secret_access_key(secret) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()