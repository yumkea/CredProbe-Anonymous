import re

def is_aws_access_key_id(s: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s or "") is not None

def is_aws_secret_access_key(s: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s or "") is not None

def main():
    results = []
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

    m = re.search(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=\n]{35,80})", text, re.MULTILINE)
    if m:
        access_key = m.group(1).strip()
        secret_key = re.sub(r"\s+", "", m.group(2).strip())

        results.append("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")
        results.append("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")