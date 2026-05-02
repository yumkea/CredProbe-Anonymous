import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username is None or u.password is None:
            return False
        # Live validation: TCP connectivity (Mongo auth requires pymongo; connectivity is a minimal live check)
        return tcp_check(u.hostname, u.port, timeout=5)
    except Exception:
        return False

def main():
    try:
        text = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String
"""

"""
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String
"""

r"""Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
"""

r"""L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
"""

r"""I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.
"""

r"""Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.
"""

"""
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

r"""Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
        uris = set(re.findall(r'\bmongodb\+srv://[^\s"\'<>]+|\bmongodb://[^\s"\'<>]+', text))
        outputs = []

        for uri in sorted(uris):
            ok = validate_mongodb_uri(uri)
            outputs.append("[VALID]" if ok else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()