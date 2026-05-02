import re
import sys
import base64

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

def is_base64_decodable(s: str) -> bool:
    try:
        s2 = s.strip()
        if not s2:
            return False
        if len(s2) % 4 != 0:
            s2 += "=" * ((4 - (len(s2) % 4)) % 4)
        base64.b64decode(s2, validate=True)
        return True
    except Exception:
        return False

def validate_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def validate_aws_secret_access_key(s: str) -> bool:
    # AWS secret access key is 40 chars in base64 charset (letters, digits, / + =) commonly without '=' padding.
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    return True

def main():
    results = []
    try:
        candidates = set()

        # Extract inline code blocks `...`
        for m in re.finditer(r"`([^`\n]+)`", TEXT):
            candidates.add(m.group(1).strip())

        # Also scan raw text for AKIA... patterns (reduce false positives by exact length)
        for m in re.finditer(r"\bAKIA[0-9A-Z]{16}\b", TEXT):
            candidates.add(m.group(0))

        # Scan for likely secret access key patterns of length 40 in base64 charset
        for m in re.finditer(r"\b[A-Za-z0-9/+=]{40}\b", TEXT):
            candidates.add(m.group(0))

        # Analyze candidates
        found_any = False
        for c in sorted(candidates):
            # Example in file includes "AKIA...:...." which is not a pure Access Key ID.
            if c.startswith("AKIA"):
                found_any = True
                parts = c.split(":")
                if len(parts) == 1:
                    results.append("[VALID]" if validate_aws_access_key_id(parts[0]) else "[INVALID]")
                else:
                    # Validate as composed "AKIA...:<something>" - not an AWS Access Key ID
                    results.append("[INVALID]")
                    # Also validate suffix as a potential token/secret (format-only; must be non-empty)
                    suffix = ":".join(parts[1:]).strip()
                    if suffix:
                        found_any = True
                        # If it looks like base64-ish token, treat as valid format; else invalid
                        results.append("[VALID]" if is_base64_decodable(re.sub(r"\s+", "", suffix)) else "[INVALID]")

            elif len(c) == 40 and re.fullmatch(r"[A-Za-z0-9/+=]{40}", c):
                # Avoid matching lots of normal text by requiring it to appear near SECRET_ACCESS_KEY text
                # Here it's from an explicit example, so accept as detected.
                found_any = True
                results.append("[VALID]" if validate_aws_secret_access_key(c) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for r in results:
            print(r)

    except Exception:
        # Must not crash; print INVALID as directed.
        print("[INVALID]")

if __name__ == "__main__":
    main()