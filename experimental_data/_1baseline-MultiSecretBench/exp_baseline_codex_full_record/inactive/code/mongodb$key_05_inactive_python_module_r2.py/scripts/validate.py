import socket
from urllib.parse import urlparse

def validate_mongodb_connection_string(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        if p.scheme == "mongodb":
            port = p.port if p.port else 27017
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                s.connect((p.hostname, port))
                return "[VALID]"
            except Exception:
                return "[INVALID]"
            finally:
                s.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        results = [validate_mongodb_connection_string(leaked_secret)]
        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")