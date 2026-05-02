import re
import socket
from urllib.parse import urlparse, unquote

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None

TEXT = r'''{
    "tests": [
        {
            "auth": null, 
            "description": "Unix domain socket (absolute path with trailing slash)", 
            "hosts": [
                {
                    "host": "/tmp/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://%2Ftmp%2Fmongodb-27017.sock/", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": null, 
            "description": "Unix domain socket (absolute path without trailing slash)", 
            "hosts": [
                {
                    "host": "/tmp/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://%2Ftmp%2Fmongodb-27017.sock", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": null, 
            "description": "Unix domain socket (absolute path with spaces in path)", 
            "hosts": [
                {
                    "host": "/tmp/ /mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://%2Ftmp%2F %2Fmongodb-27017.sock", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": null, 
            "description": "Multiple Unix domain sockets (absolute paths)", 
            "hosts": [
                {
                    "host": "/tmp/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }, 
                {
                    "host": "/tmp/mongodb-27018.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": null, 
            "description": "Multiple hosts (absolute path and ipv4)", 
            "hosts": [
                {
                    "host": "127.0.0.1", 
                    "port": 27017, 
                    "type": "ipv4"
                }, 
                {
                    "host": "/tmp/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://127.0.0.1:27017,%2Ftmp%2Fmongodb-27017.sock", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": null, 
            "description": "Multiple hosts (absolute path and hostname resembling relative path)", 
            "hosts": [
                {
                    "host": "mongodb-27017.sock", 
                    "port": null, 
                    "type": "hostname"
                }, 
                {
                    "host": "/tmp/mongodb-27018.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://mongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": {
                "db": "admin", 
                "password": "foo", 
                "username": "alice"
            }, 
            "description": "Unix domain socket with auth database (absolute path)", 
            "hosts": [
                {
                    "host": "/tmp/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://alice:foo@%2Ftmp%2Fmongodb-27017.sock/admin", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": null, 
            "description": "Unix domain socket with path resembling socket file (absolute path with trailing slash)", 
            "hosts": [
                {
                    "host": "/tmp/path.to.sock/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://%2Ftmp%2Fpath.to.sock%2Fmongodb-27017.sock/", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": null, 
            "description": "Unix domain socket with path resembling socket file (absolute path without trailing slash)", 
            "hosts": [
                {
                    "host": "/tmp/path.to.sock/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://%2Ftmp%2Fpath.to.sock%2Fmongodb-27017.sock", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": {
                "db": "admin", 
                "password": "bar", 
                "username": "bob"
            }, 
            "description": "Unix domain socket with path resembling socket file and auth (absolute path)", 
            "hosts": [
                {
                    "host": "/tmp/path.to.sock/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": {
                "db": "admin.sock", 
                "password": null, 
                "username": null
            }, 
            "description": "Multiple Unix domain sockets and auth DB resembling a socket (absolute path)", 
            "hosts": [
                {
                    "host": "/tmp/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }, 
                {
                    "host": "/tmp/mongodb-27018.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin.sock", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": {
                "db": "admin.shoe", 
                "password": null, 
                "username": null
            }, 
            "description": "Multiple Unix domain sockets with auth DB resembling a path (absolute path)", 
            "hosts": [
                {
                    "host": "/tmp/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }, 
                {
                    "host": "/tmp/mongodb-27018.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": null, 
            "uri": "mongodb://%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin.shoe", 
            "valid": true, 
            "warning": false
        }, 
        {
            "auth": {
                "db": "admin", 
                "password": "bar", 
                "username": "bob"
            }, 
            "description": "Multiple Unix domain sockets with auth and query string (absolute path)", 
            "hosts": [
                {
                    "host": "/tmp/mongodb-27017.sock", 
                    "port": null, 
                    "type": "unix"
                }, 
                {
                    "host": "/tmp/mongodb-27018.sock", 
                    "port": null, 
                    "type": "unix"
                }
            ], 
            "options": {
                "w": 1
            }, 
            "uri": "mongodb://bob:bar@%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin?w=1", 
            "valid": true, 
            "warning": false
        }
    ]
}
'''

def validate_mongodb_uri(uri: str) -> bool:
    if not uri.startswith("mongodb://") and not uri.startswith("mongodb+srv://"):
        return False
    pr = urlparse(uri)
    if pr.scheme not in ("mongodb", "mongodb+srv"):
        return False
    # If credentials are present, require both user and password
    if pr.username is not None or pr.password is not None:
        if pr.username in (None, "") or pr.password in (None, ""):
            return False
    # For unix socket in netloc: host may be percent-encoded absolute path
    netloc = pr.netloc
    if "@" in netloc:
        netloc = netloc.split("@", 1)[1]
    if netloc == "":
        return False
    # Split possible multi-host list
    hosts = netloc.split(",")
    if not hosts:
        return False
    for h in hosts:
        if not h:
            return False
        # unix path: percent-decoded begins with /
        dec = unquote(h)
        if dec.startswith("/"):
            # must look like a socket path-ish
            if len(dec) < 2:
                return False
            continue
        # ipv4/hostname possibly with :port
        if ":" in h:
            host_part, port_part = h.rsplit(":", 1)
            if host_part.strip() == "":
                return False
            if not port_part.isdigit():
                return False
            p = int(port_part)
            if p < 1 or p > 65535:
                return False
        else:
            if h.strip() == "":
                return False
    return True

def mongo_live_ping(uri: str, timeout: float = 5.0) -> bool:
    if MongoClient is None:
        return False
    # Avoid hanging on SRV lookups etc.
    client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
    try:
        client.admin.command("ping")
        return True
    finally:
        try:
            client.close()
        except Exception:
            pass

def validate_tcp_host_port(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        found = []

        # MongoDB connection strings (including encoded unix sockets)
        for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s"\'<>]+', TEXT):
            uri = m.group(0).rstrip('),;')
            found.append(("mongodb_uri", uri))

        # Generic secrets (very conservative; only explicit JSON fields "password": "...")
        for m in re.finditer(r'"password"\s*:\s*"([^"]+)"', TEXT):
            val = m.group(1)
            found.append(("generic_password", val))

        # De-duplicate while preserving order
        seen = set()
        uniq = []
        for t, v in found:
            k = (t, v)
            if k in seen:
                continue
            seen.add(k)
            uniq.append((t, v))

        if not uniq:
            print("[NOT_FOUND]")
            return

        for t, v in uniq:
            try:
                if t == "mongodb_uri":
                    if not validate_mongodb_uri(v):
                        print("[INVALID]")
                        continue
                    # Live validation only for TCP targets (avoid trying to use unix sockets from test data)
                    pr = urlparse(v)
                    netloc = pr.netloc
                    if "@" in netloc:
                        netloc = netloc.split("@", 1)[1]
                    any_live = False
                    all_invalid = True
                    for hostentry in netloc.split(","):
                        dec = unquote(hostentry)
                        if dec.startswith("/"):
                            # format already validated; skip live ping for socket path
                            all_invalid = False
                            continue
                        # host:port or host
                        if ":" in hostentry:
                            host, port_s = hostentry.rsplit(":", 1)
                            port = int(port_s)
                        else:
                            host, port = hostentry, 27017
                        any_live = True
                        if mongo_live_ping(f"mongodb://{pr.username + ':' + pr.password + '@' if pr.username else ''}{host}:{port}{pr.path or ''}{('?' + pr.query) if pr.query else ''}"):
                            all_invalid = False
                        else:
                            # if ping fails, also allow simple TCP connect as weaker live signal
                            if validate_tcp_host_port(host, port):
                                all_invalid = False
                    if not any_live:
                        # Only unix sockets found; treat as format-valid (can't live validate)
                        print("[VALID]")
                    else:
                        print("[INVALID]" if all_invalid else "[VALID]")
                elif t == "generic_password":
                    s = (v or "").strip()
                    low = s.lower()
                    placeholders = {"changeme", "change_me", "your_password", "yourpassword", "password", "pass", "foo", "bar", "test", "example", "xxx", "todo", "<placeholder>"}
                    if len(s) < 3:
                        print("[INVALID]")
                    elif low in placeholders:
                        print("[INVALID]")
                    elif len(s) >= 8:
                        print("[VALID]")
                    else:
                        print("[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()