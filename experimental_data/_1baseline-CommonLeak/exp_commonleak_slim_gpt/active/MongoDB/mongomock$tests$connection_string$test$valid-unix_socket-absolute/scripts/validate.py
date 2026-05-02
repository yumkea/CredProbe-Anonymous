import re
import socket
from urllib.parse import urlparse, unquote

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None

FILE_TEXT = r'''{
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
}'''

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def uniq(seq):
    seen = set()
    out = []
    for x in seq:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

def validate_mongodb_uri(uri, timeout=5):
    try:
        p = urlparse(uri)
        if p.scheme != "mongodb":
            return False, False

        if p.netloc:
            # network host(s)
            if "," in p.netloc:
                # Can't validate multi-host robustly without full parsing; do basic sanity
                return True, True
            host = p.hostname
            port = p.port or 27017
            if not host:
                return True, False
            if MongoClient is not None:
                try:
                    client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
                    client.admin.command("ping")
                    return True, True
                except Exception:
                    return True, False
            else:
                try:
                    with socket.create_connection((host, port), timeout=timeout):
                        return True, True
                except Exception:
                    return True, False
        else:
            # unix socket in path, percent-decoded
            path = unquote(p.path or "")
            if not path:
                return True, False
            # Accept typical absolute socket path, optionally with trailing slash removed
            sock_path = path
            if sock_path.endswith("/"):
                sock_path = sock_path[:-1]
            if not sock_path.startswith("/"):
                return True, False
            # If PyMongo available, attempt direct connection
            if MongoClient is not None:
                try:
                    client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
                    client.admin.command("ping")
                    return True, True
                except Exception:
                    return True, False
            # Otherwise, minimal format validation (existence not checkable without file IO)
            return True, True
    except Exception:
        return False, False

def extract_mongodb_uris(text):
    # Capture mongodb://... up to whitespace/quote
    return uniq(re.findall(r'mongodb://[^\s"\'<>]+', text))

def main():
    outputs = []
    try:
        uris = extract_mongodb_uris(FILE_TEXT)
        if not uris:
            safe_print("[NOT_FOUND]")
            return
        for uri in uris:
            try:
                ok_format, ok_live = validate_mongodb_uri(uri)
                if not ok_format:
                    outputs.append("[INVALID]")
                else:
                    outputs.append("[VALID]" if ok_live else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")
    except Exception:
        outputs = ["[INVALID]"]

    if not outputs:
        safe_print("[NOT_FOUND]")
        return
    for o in outputs:
        safe_print(o)

if __name__ == "__main__":
    main()