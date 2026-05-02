import re
import base64

def validate_openssh_private_key(text):
    m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----([\s\S]*?)-----END OPENSSH PRIVATE KEY-----", text)
    if not m:
        return None
    body = m.group(1)
    cleaned = re.sub(r"\s+", "", body)
    try:
        if len(cleaned) < 32:
            return False
        base64.b64decode(cleaned, validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        content = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: ----BEGIN OPENSSH PRIVATE
...
-----BEGIN OPENSSH PRIVATE KEY-----
EAAAABG5vbmUAAAAEb9uZQAAAAAAAAABAAABFwAAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArcOpezH8Xnjr8fztISoCla57OGAhLcI0SMRE0nVhFjE3 NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeh8R0U2F9y9zROOhU 4Pm5EaSGnhHuRBO2mlOvF5
...
-----END OPENSSH PRIVATE KEY-----
"""
        results = []
        key_status = validate_openssh_private_key(content)
        if key_status is True:
            results.append("[VALID]")
        elif key_status is False:
            results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()