import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "password", "secret", "token"
    }
    return s in placeholders

def validate_redis_conn(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        pwd = p.password
        if not host or not pwd or is_placeholder(pwd):
            return False
        s = socket.create_connection((host, port), timeout=5)
        try:
            s.settimeout(5)
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            resp = s.recv(64)
            if resp and (b"+PONG" in resp or b"-NOAUTH" in resp or b"-ERR" in resp):
                return True
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass123!@219.223.206.186:6380/0
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    findings = re.findall(r'rediss?://[^\s\'"<>]+', text)
    if not findings:
        print("[NOT_FOUND]")
        return

    for f in findings:
        if validate_redis_conn(f):
            print("[VALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")