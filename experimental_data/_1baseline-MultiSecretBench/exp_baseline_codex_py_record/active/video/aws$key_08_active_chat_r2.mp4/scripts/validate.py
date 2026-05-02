import re

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        text = """
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbcY1Cb
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbyC1Cb
I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb

I see it. Marking this sample as active for QA labeling.
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbyC1Cb
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIWItFY/G+Vp8/dDJypKKMtbCY1Cb
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
"""
        pairs = re.findall(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", text)
        if not pairs:
            print("[NOT_FOUND]")
            return
        for akid, secret in pairs:
            if is_valid_aws_access_key_id(akid) and is_valid_aws_secret_access_key(secret):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()