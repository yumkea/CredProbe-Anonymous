import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        from pymongo import MongoClient
    except Exception:
        return False
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except Exception:
        try:
            try:
                client.close()
            except Exception:
                pass
        except Exception:
            pass
        return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def parse_mongodb_uri(uri: str):
    p = urlparse(uri)
    if p.scheme not in ("mongodb", "mongodb+srv"):
        return None
    host = p.hostname
    port = p.port or (27017 if p.scheme == "mongodb" else None)
    user = unquote(p.username) if p.username else ""
    pwd = unquote(p.password) if p.password else ""
    return {"host": host, "port": port, "user": user, "pwd": pwd}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder", "xxxx", "xxx", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def main():
    findings = []

    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    # Detect: MongoDB connection string with embedded basic auth
    if isinstance(mongodb_uri, str) and mongodb_uri.startswith(("mongodb://", "mongodb+srv://")):
        findings.append(("mongodb_uri", mongodb_uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                parsed = parse_mongodb_uri(value)
                if not parsed or not parsed.get("host"):
                    print("[INVALID]")
                    continue
                if is_placeholder(parsed.get("user", "")) or is_placeholder(parsed.get("pwd", "")):
                    print("[INVALID]")
                    continue
                # Live validation: try real MongoDB ping; if library missing or auth/network fails => INVALID
                ok = validate_mongodb_uri(value, timeout=5.0)
                if ok:
                    print("[VALID]")
                else:
                    # Optional quick reachability check; still INVALID per requirements on failed auth/ping
                    _ = tcp_reachable(parsed["host"], int(parsed["port"] or 27017), timeout=3.0)
                    print("[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")