import re
import sys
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
        if not u.hostname:
            return False
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if port <= 0 or port > 65535:
            return False
        if u.username is None or u.password is None:
            return False
        if len(u.username) == 0 or len(u.password) == 0:
            return False
        return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        content = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String
"""

        content += r"""

Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String
"""

        content += r"""
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
"""

        content += r"""
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
"""

        content += r"""
I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.
"""

        content += r"""
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.
"""

        content += r"""
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

        content += r"""
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

        # Detect MongoDB connection strings
        mongo_pat = re.compile(r'\bmongodb(?:\+srv)?://[^\s\'"<>()`]+', re.IGNORECASE)
        found = []
        for m in mongo_pat.finditer(content):
            uri = m.group(0).rstrip('.,;')
            found.append(uri)

        # Deduplicate while preserving order
        seen = set()
        uniques = []
        for x in found:
            if x not in seen:
                seen.add(x)
                uniques.append(x)

        if not uniques:
            print("[NOT_FOUND]")
            return

        # Validate each found secret/PII instance (here: MongoDB connection string)
        for uri in uniques:
            try:
                ok = validate_mongodb_uri(uri)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; treat as invalid finding set
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()