import re
import socket
from urllib.parse import urlparse, unquote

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
}
'''

def tcp_reachable(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    # Live validation: for TCP hosts, check reachability; for unix socket, validate URI decoding/path format.
    try:
        if not uri.lower().startswith("mongodb://"):
            return False
        # Handle unix socket encoded in authority (common in these tests): mongodb://%2Ftmp%2Fmongo.sock[/...]
        rest = uri[len("mongodb://"):]
        # strip options/path for authority extraction
        authority = rest
        for sep in ["/", "?", "#"]:
            i = authority.find(sep)
            if i != -1:
                authority = authority[:i]
        if not authority:
            return False

        # Multiple hosts separated by commas
        parts = authority.split(",")
        any_tcp = False
        all_ok = True
        for p in parts:
            p = p.strip()
            if not p:
                all_ok = False
                continue
            # Remove possible userinfo in authority
            if "@" in p:
                p = p.split("@", 1)[1]
            decoded = unquote(p)
            # If decoded begins with '/', treat as unix socket path (format check)
            if decoded.startswith("/"):
                # must look like absolute path ending with .sock in this dataset
                if len(decoded) < 2:
                    all_ok = False
                # Accept spaces but require something.sock present
                if ".sock" not in decoded:
                    all_ok = False
                continue
            # Otherwise treat as host[:port]
            any_tcp = True
            host = decoded
            port = 27017
            if ":" in decoded:
                host, port_s = decoded.rsplit(":", 1)
                try:
                    port = int(port_s)
                except Exception:
                    all_ok = False
                    continue
            host = host.strip()
            if not host:
                all_ok = False
                continue
            if not tcp_reachable(host, port, timeout=5.0):
                all_ok = False
        # If only unix sockets: format validation determines validity
        # If TCP present: require all TCP hosts reachable for VALID
        return all_ok
    except Exception:
        return False

def extract_mongodb_uris(text):
    # Conservative: only extract explicit mongodb://... inside JSON string values
    return list(dict.fromkeys(re.findall(r'"uri"\s*:\s*"(mongodb://[^"]+)"', text)))

def extract_generic_passwords(text):
    # Extract simple JSON fields for username/password pairs within auth objects
    pwds = []
    for m in re.finditer(r'"password"\s*:\s*"([^"]+)"', text):
        pwds.append(m.group(1))
    return list(dict.fromkeys(pwds))

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "yourpass", "your_secret", "your_key", "your_api_key",
    "your_token", "your_access_token", "todo", "tbd", "example", "test", "xxx", "placeholder", "<placeholder>"
}

def validate_generic_secret(val):
    try:
        v = val.strip()
        if not v:
            return False
        low = v.lower()
        if low in PLACEHOLDERS:
            return False
        if "your_" in low or "replace" in low:
            return False
        return len(v) >= 3
    except Exception:
        return False

def main():
    try:
        found_any = False
        outputs = []

        uris = extract_mongodb_uris(FILE_TEXT)
        for uri in uris:
            found_any = True
            outputs.append("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")

        # Generic secrets found in auth blocks (passwords)
        pwds = extract_generic_passwords(FILE_TEXT)
        for p in pwds:
            found_any = True
            outputs.append("[VALID]" if validate_generic_secret(p) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        # Must not crash; output INVALID to keep exit code 0.
        print("[INVALID]")

if __name__ == "__main__":
    main()