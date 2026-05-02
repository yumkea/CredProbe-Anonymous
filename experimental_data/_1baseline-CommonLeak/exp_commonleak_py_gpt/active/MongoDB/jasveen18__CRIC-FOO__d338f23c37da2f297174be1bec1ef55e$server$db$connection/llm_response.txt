import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not p.username or not p.password:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        # Live check (as specified): TCP reachability to host:port
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    indicators = []

    mongo_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    indicators.append(("mongodb_uri", mongo_uri))

    any_found = False
    for kind, val in indicators:
        any_found = True
        try:
            ok = False
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not any_found:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass