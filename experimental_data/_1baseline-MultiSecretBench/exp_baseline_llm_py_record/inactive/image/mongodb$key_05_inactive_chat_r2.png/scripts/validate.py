import re
import socket
from urllib.parse import urlparse, unquote

CONTENT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

def tcp_check(host, port, timeout=5.0):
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

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if p.scheme == "mongodb":
            if port is None:
                port = 27017
            if port <= 0 or port > 65535:
                return False
        # basic credential presence check if provided
        if p.username is not None:
            _ = unquote(p.username)
        if p.password is not None:
            _ = unquote(p.password)
        # live validation per spec: do TCP port connectivity check (ping is for pymongo, but only TCP is required for some DBs;
        # for MongoDB we will do a lightweight TCP connect check to avoid dependency on server auth/mechanism)
        if p.scheme == "mongodb":
            return tcp_check(p.hostname, port, timeout=5.0)
        else:
            # mongodb+srv uses DNS seedlist; without DNS libraries and SRV resolution, only do format check
            return True
    except Exception:
        return False

def main():
    outputs = []

    try:
        mongo_uris = []
        # conservative regex: mongodb://... up to whitespace
        for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s<>"\']+', CONTENT):
            mongo_uris.append(m.group(0).rstrip(').,;]'))

        for uri in mongo_uris:
            ok = validate_mongodb_uri(uri)
            outputs.append("[VALID]" if ok else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # must not crash; output invalid if something went wrong during processing
        print("[INVALID]")

if __name__ == "__main__":
    main()