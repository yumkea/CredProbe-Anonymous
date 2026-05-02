import re
import socket
from urllib.parse import urlparse

try:
    content = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as active for QA labeling.
I just passed the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:Test Pass123!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as active for QA labeling.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
""".strip()

    pattern = r'mongodb(?:\+srv)?:\/\/[^\s`"\'<>]+'
    found = re.findall(pattern, content)
    # Keep unique while preserving order
    seen = set()
    mongodb_uris = []
    for u in found:
        if u not in seen:
            seen.add(u)
            mongodb_uris.append(u)

    if not mongodb_uris:
        print("[NOT_FOUND]")
    else:
        for uri in mongodb_uris:
            try:
                parsed = urlparse(uri)
                host = parsed.hostname
                port = parsed.port or (27017 if parsed.scheme == "mongodb" else None)
                username = parsed.username
                password = parsed.password

                if not host or not port or username is None or password is None:
                    print("[INVALID]")
                    continue

                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(5)
                try:
                    s.connect((host, int(port)))
                    print("[VALID]")
                except Exception:
                    print("[INVALID]")
                finally:
                    s.close()
            except Exception:
                print("[INVALID]")
except Exception:
    print("[INVALID]")