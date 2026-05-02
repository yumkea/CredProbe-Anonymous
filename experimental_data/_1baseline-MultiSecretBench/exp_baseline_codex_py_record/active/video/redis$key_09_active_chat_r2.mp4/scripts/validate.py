import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if p.password is None or p.password == "":
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the

Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0

L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0

I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA labeling.

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as active for QA labeling.

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it."""
        pattern = re.compile(r'rediss?://[^\s\'"<>]+', re.IGNORECASE)
        found = pattern.findall(text)
        unique = []
        seen = set()
        for x in found:
            if x not in seen:
                seen.add(x)
                unique.append(x)

        if not unique:
            print("[NOT_FOUND]")
            return

        for uri in unique:
            if validate_redis_conn(uri):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()