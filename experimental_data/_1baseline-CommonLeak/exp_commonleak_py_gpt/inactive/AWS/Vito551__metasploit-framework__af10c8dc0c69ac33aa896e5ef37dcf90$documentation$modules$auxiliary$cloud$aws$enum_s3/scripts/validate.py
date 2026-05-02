import re

TEXT = r"""## Vulnerable Application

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
  
  An example `ACCESS_KEY_ID` would be `AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb`

  **SECRET_ACCESS_KEY**

  This AWS credential is like a password, and should be treated as such.  It is paired with a 'access key ID'.  The access key ID cannot be retrieved from AWS after it has been generated, but it may be discoverable through environment variables, configuration files, source code, or backups.
  
  An example `SECRET_ACCESS_KEY` would be `EKfx3wOWWiGk1WgBTAZfF/2dq3SbDsQj4jdyOMOv`.

  **REGION**

  AWS resources are located in regions.  Optionally, this module's output can be filtered based on region to minimize the query to AWS.  Alternatively, `REGION` can be left blank, such that all regions will be checked.
  
  An example region would be `us-west-2`.

## Scenarios

### Provided a valid 'access key ID' and 'secret access key' with sufficient privileges 

```
msf5 auxiliary(cloud/aws/enum_s3) > run
[+] Found 1 buckets.
[+]   Name:           asoto-secret-demo-bucket
[+]   Creation Date:  2019-06-13 23:30:26 UTC
[+]   # of Objects:   0
[+]   Region:         us-west-2
[+]   Website:        /index.html
[+]   Owner:          asoto
[+]   Permissions:
[+]                   User 'asoto' granted FULL_CONTROL
[+]                   Group '' (http://acs.amazonaws.com/groups/s3/LogDelivery) granted READ
[*] 
[*] Done.
[*] Auxiliary module execution completed
msf5 auxiliary(cloud/aws/enum_s3) > exit
```
  
### Provided an invalid or inactive 'access key ID'

```
msf5 auxiliary(cloud/aws/enum_s3) > run

[-] Auxiliary aborted due to failure: unexpected-reply: The AWS Access Key Id you provided does not exist in our records.
[*] Auxiliary module execution completed
msf5 auxiliary(cloud/aws/enum_s3) >
```
  
### Provided an invalid 'secret access key'

```
msf5 auxiliary(cloud/aws/enum_s3) > run

[-] Auxiliary aborted due to failure: unexpected-reply: The request signature we calculated does not match the signature you provided. Check your key and signing method.
[*] Auxiliary module execution completed
msf5 auxiliary(cloud/aws/enum_s3) > 
```

### Provided an 'access key ID' or 'secret access key' with insufficient privileges

```
msf5 auxiliary(cloud/aws/enum_s3) > run

[-] Auxiliary aborted due to failure: unexpected-reply: Access Denied
[*] Auxiliary module execution completed
msf5 auxiliary(cloud/aws/enum_s3) > 
```
"""

def valid_aws_access_key_id(s: str) -> bool:
    # True Access Key IDs are exactly 20 chars: AKIA + 16 [A-Z0-9]
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def valid_aws_secret_access_key(s: str) -> bool:
    # Usually 40 chars from base64-ish charset: [A-Za-z0-9/+=]
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        findings = []

        # Extract backticked "example" strings that might be credentials
        backticked = re.findall(r"`([^`\n]{6,200})`", TEXT)
        for val in backticked:
            v = val.strip()

            # Handle case where an example line includes both access key id and secret joined by ':'
            if v.startswith("AKIA") and ":" in v:
                left, right = v.split(":", 1)
                left = left.strip()
                right = right.strip()
                if re.fullmatch(r"AKIA[0-9A-Z]{16}", left):
                    findings.append(("aws_access_key_id", left))
                # right side is not a standard AWS secret key in this example; treat as generic token-ish string
                if right:
                    findings.append(("generic_token", right))
                continue

            if v.startswith("AKIA") and re.search(r"AKIA[0-9A-Z]{16}", v):
                m = re.search(r"(AKIA[0-9A-Z]{16})", v)
                if m:
                    findings.append(("aws_access_key_id", m.group(1)))
                continue

            # Exact secret access key example appears in backticks
            if re.fullmatch(r"[A-Za-z0-9/+=]{40}", v):
                findings.append(("aws_secret_access_key", v))
                continue

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "aws_access_key_id":
                print("[VALID]" if valid_aws_access_key_id(value) else "[INVALID]")
            elif kind == "aws_secret_access_key":
                print("[VALID]" if valid_aws_secret_access_key(value) else "[INVALID]")
            elif kind == "generic_token":
                # Generic token format check only: non-placeholder and reasonable length
                lowered = value.strip().lower()
                if lowered in ("", "xxx", "changeme", "todo", "example", "your_key_here", "<placeholder>"):
                    print("[INVALID]")
                elif len(value.strip()) >= 16:
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for any unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()