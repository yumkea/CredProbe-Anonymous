import re
import sys
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        host = u.hostname
        port = u.port or 5432
        if not host or not isinstance(port, int):
            return False
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        text = """以下是校正后的完整文字内容：

```
Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
```
"""
        found = []

        # PostgreSQL connection string
        for m in re.finditer(r'\bpostgres(?:ql)?://[^\s<>"\']+', text):
            uri = m.group(0).rstrip(').,;')
            found.append(("postgresql", uri))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "postgresql":
                ok = validate_postgres_conn(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; output INVALID for any unexpected error paths.
        print("[INVALID]")

if __name__ == "__main__":
    main()