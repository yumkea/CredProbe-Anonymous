import socket
import re
from urllib.parse import urlparse

def validate_redis_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme != "redis":
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.settimeout(5)
        auth_cmd = f"*2\r\n$4\r\nAUTH\r\n${len(p.password)}\r\n{p.password}\r\n".encode("utf-8")
        s.sendall(auth_cmd)
        resp = s.recv(1024)
        s.close()
        if resp.startswith(b"+OK"):
            return True
        if b"NOAUTH" in resp or b"WRONGPASS" in resp or b"ERR" in resp:
            return False
        return False
    except Exception:
        return False

def main():
    try:
        text = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Redis Connection String
Status Label: active
Exact Credential: redis://:TestPass123!@219.223.206.186:6380/0
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        matches = re.findall(r"redis://[^\s'\"<>]+", text)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            if validate_redis_conn(m):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()