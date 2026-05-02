import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def main():
    try:
        text = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6IPIPW7ODHGGKOWU:188ld0sy64wfIW

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW

Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJyPKKMtbCY1Cb

L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDJyPKKMtbCY1Cb
Mina

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA labeling.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbcY1Cb

I see it. Marking this sample as inactive for QA labeling.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPlPW7QDHGGKQWU:188Id0sy64wfIWXtFY/G+Vp8/dDjypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDjypKKMtbCY1Cb

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.

Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPlPW7QDHGGKQWU:188Id0sy64wflW
XtFY/G+Vp8/dDjypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA
labeling.

Leave it for the screenshot set and then rotate it.

Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW
XtFY/G+Vp8/dDJypKKMt bCY1Cb

I see it. Marking this sample as inactive for QA
labeling.

Leave it for the screenshot set and then rotate it.
"""
        found_any = False

        # Detect AWS Access Key IDs robustly with boundary checks
        access_keys = set(re.findall(r"(?<![A-Z0-9])(AKIA[0-9A-Z]{16})(?![A-Z0-9])", text))
        for k in sorted(access_keys):
            found_any = True
            if is_aws_access_key_id(k):
                print("[VALID]")
            else:
                print("[INVALID]")

        # Detect potential AWS Secret Access Keys in context after AKIA:<secret> or nearby tokens.
        # AWS secret key canonical format: 40 chars from [A-Za-z0-9/+=]
        secret_candidates = set()

        for m in re.finditer(r"AKIA[0-9A-Z]{16}\s*:\s*([A-Za-z0-9/+=]{8,80})", text):
            secret_candidates.add(m.group(1).strip())

        for m in re.finditer(r"\b([A-Za-z0-9/+=]{40})\b", text):
            secret_candidates.add(m.group(1).strip())

        for s in sorted(secret_candidates):
            found_any = True
            if re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()