import socket
from urllib.parse import urlparse, unquote


def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme != "mongodb":
            return False

        # Unix domain socket URI (host is percent-encoded absolute path)
        if "%2F" in uri or "%2f" in uri:
            # Basic structural check: has mongodb:// and decodes to absolute path-like
            after = uri.split("mongodb://", 1)[1]
            hostpart = after.split("/", 1)[0]
            first_host = hostpart.split(",", 1)[0]
            decoded = unquote(first_host)
            if decoded.startswith("/") and len(decoded) >= 2:
                return True
            return False

        # TCP host:port validation (reachability)
        host = p.hostname
        port = p.port or 27017
        if not host:
            return False
        return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False


def main():
    # Extracted secrets (MongoDB connection string with embedded credentials)
    uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    results = []
    try:
        # Live validation method for DB category per instructions: TCP port connectivity check for host:port
        ok = validate_mongodb_uri(uri)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return
    for r in results:
        print(r)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")