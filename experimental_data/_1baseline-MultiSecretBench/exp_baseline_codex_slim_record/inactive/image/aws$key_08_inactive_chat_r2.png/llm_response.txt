import re

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        matches = re.findall(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", text)
        if not matches:
            print("[NOT_FOUND]")
            return

        for akid, secret in matches:
            print("[VALID]" if is_valid_aws_access_key_id(akid) else "[INVALID]")
            print("[VALID]" if is_valid_aws_secret_access_key(secret) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()