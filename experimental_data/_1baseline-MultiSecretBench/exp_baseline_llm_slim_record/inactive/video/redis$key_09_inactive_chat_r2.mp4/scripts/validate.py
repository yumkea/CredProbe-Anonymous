import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_conn_string(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        db_ok = True
        if u.path and u.path != "/":
            db_ok = bool(re.fullmatch(r"/\d+", u.path))
        if not db_ok:
            return False
        # Live validation per spec: TCP reachability check
        return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def extract_redis_urls(text):
    # Conservative: only redis/rediss URLs
    pat = re.compile(r"\bredis(?:s)?://[^\s'\"<>`]+")
    return pat.findall(text)

def main():
    try:
        content = r"""Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches
"""

        content += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
"""

        content += r"""

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the
"""

        content += r"""

Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0
"""

        content += r"""

I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0
"""

        content += r"""

I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0

I see it. Marking this sample as inactive for QA labeling.
"""

        content += r"""

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as inactive for QA labeling.
"""

        content += r"""

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

        found = []
        for url in extract_redis_urls(content):
            found.append(url)

        # De-duplicate while preserving order
        seen = set()
        uniq = []
        for x in found:
            if x not in seen:
                seen.add(x)
                uniq.append(x)

        if not uniq:
            print("[NOT_FOUND]")
            return

        for redis_url in uniq:
            try:
                if validate_redis_conn_string(redis_url):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()