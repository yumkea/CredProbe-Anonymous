import re

CONTENT = r"""## Vulnerable Application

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

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api[_-]?key|key|token|secret|password)[_-]?here|changeme|todo|tbd|example|test|placeholder|null|none|n/?a)$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip("'\"")
    return bool(PLACEHOLDER_RE.match(v))

def validate_aws_access_key_id(val: str) -> bool:
    v = val.strip()
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", v))

def validate_aws_secret_access_key(val: str) -> bool:
    v = val.strip()
    # AWS secret access key: 40 chars, typically base64-ish charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", v))

def extract_candidates(text: str):
    found = []
    # Example values in backticks
    for m in re.finditer(r"`(AKIA[0-9A-Z]{16})`", text):
        found.append(("aws_access_key_id", m.group(1)))
    for m in re.finditer(r"`([A-Za-z0-9/+=]{40})`", text):
        # Try to avoid matching arbitrary 40-char sequences; require context nearby
        start = max(0, m.start() - 80)
        end = min(len(text), m.end() + 80)
        ctx = text[start:end]
        if re.search(r"SECRET_ACCESS_KEY|secret access key", ctx, re.IGNORECASE):
            found.append(("aws_secret_access_key", m.group(1)))
    return found

def main():
    try:
        candidates = extract_candidates(CONTENT)
        if not candidates:
            print("[NOT_FOUND]")
            return

        any_printed = False
        for typ, val in candidates:
            if is_placeholder(val):
                print("[INVALID]")
                any_printed = True
                continue

            if typ == "aws_access_key_id":
                print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
                any_printed = True
            elif typ == "aws_secret_access_key":
                print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
                any_printed = True

        if not any_printed:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid finding state
        print("[INVALID]")

if __name__ == "__main__":
    main()