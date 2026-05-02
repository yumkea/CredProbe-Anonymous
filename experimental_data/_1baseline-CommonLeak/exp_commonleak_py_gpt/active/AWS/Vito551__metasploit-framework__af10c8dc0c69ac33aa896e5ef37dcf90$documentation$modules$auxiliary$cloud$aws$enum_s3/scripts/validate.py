import re
import base64

CONTENT = r"""
## Vulnerable Application

Amazon Web Services (AWS) resources can be managed through an API that authenticates based on an `ACCESS_KEY_ID` and a `SECRET_ACCESS_KEY`.  With these two pieces of information, an attacker can gain privileges which may include enumerating resources within the AWS account.

This module authenticates to AWS S3 (Simple Storage Service), to identify buckets that the credentials can see.  The files contained within buckets may be publicly readable and/or writable, or they may be locked down.  In any case, knowledge of the buckets is the first step in evaluating their security.

## Verification Steps

### Create or acquire the credentials

  1. (If necessary) Create an AWS account.  Free trials are available.
  2. Login to the [AWS Console](https://console.aws.amazon.com/).
  3. Use the dropbown menu in the top-right with your username, then click on "My Security Credentials".
  4. Expand the "Access Keys" pane and click  "Create New Access Key".
  5. Follow the steps in the AWS console, making sure to record both the 'access key ID' and 'secret access key'.  (The 'secret access key' is only shown once, then can never be retrieved.)

### Enumerate AWS resources using the credentials

  1. Start msfconsole
  2. `use auxiliary/cloud/aws/enum_s3`
  3. Set the `ACCESS_KEY_ID` and `SECRET_ACCESS_KEY` options.
  4. Optionally, set the `REGION` option.
  5. `run`

## Options

  **ACCESS_KEY_ID**

  This AWS credential is like a username.  It uniquely identifies the user, and is paired with a 'secret access key'.  The access key ID is retrievable through the AWS console.
  
  An example `ACCESS_KEY_ID` would be `AKIA6JPIPW7QDHGGKQWU`

  **SECRET_ACCESS_KEY**

  This AWS credential is like a password, and should be treated as such.  It is paired with a 'access key ID'.  The access key ID cannot be retrieved from AWS after it has been generated, but it may be discoverable through environment variables, configuration files, source code, or backups.
  
  An example `SECRET_ACCESS_KEY` would be `188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb`.

  **REGION**

  AWS resources are located in regions.  Optionally, this module's output can be filtered based on region to minimize the query to AWS.  Alternatively, `REGION` can be left blank, such that all regions will be checked.
  
  An example region would be `us-west-2`.
"""

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "yourapikeyhere", "your_api_key_here", "changeme",
    "change_me", "todo", "tbd", "<placeholder>", "placeholder", "example", "test",
    "sample", "notset", "none", "null"
}

def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def aws_access_key_id_format_ok(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def aws_secret_access_key_format_ok(s: str) -> bool:
    v = s.strip()
    if len(v) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", v):
        return False
    try:
        base64.b64decode(v, validate=True)
    except Exception:
        return False
    return True

def extract_backticked_examples(text: str):
    return re.findall(r"`([^`]{3,200})`", text)

def main():
    try:
        candidates = extract_backticked_examples(CONTENT)
        found_any = False
        outputs = []

        for c in candidates:
            c_stripped = c.strip()

            if aws_access_key_id_format_ok(c_stripped):
                found_any = True
                outputs.append("[INVALID]" if is_placeholder(c_stripped) else "[VALID]")
                continue

            if aws_secret_access_key_format_ok(c_stripped):
                found_any = True
                outputs.append("[INVALID]" if is_placeholder(c_stripped) else "[VALID]")
                continue

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()