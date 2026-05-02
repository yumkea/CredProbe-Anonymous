import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        redis_matches = re.findall(r'rediss?://[^\s\'"<>]+', content)
        if not redis_matches:
            print("[NOT_FOUND]")
        else:
            for uri in redis_matches:
                if validate_redis_conn(uri):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")