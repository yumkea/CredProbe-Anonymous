import socket
from urllib.parse import urlparse, unquote


def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if not tcp_check(p.hostname, int(p.port), timeout=5.0):
            return False
        return True
    except Exception:
        return False


def main():
    try:
        candidates = [
            "redis://:TestPass124!@219.223.206.186:6380/0",
            "redis://TestPass124!@219.223.206.186:6380/0",
        ]

        found = []
        for u in candidates:
            if u not in found:
                found.append(u)

        if not found:
            print("[NOT_FOUND]")
            return

        # Prefer strict parsing: the second URL is malformed (password without username),
        # so treat it as INVALID without network attempt.
        for u in found:
            p = urlparse(u)
            # urlparse treats "redis://password@host" as username=password; no password field.
            # This is not a valid Redis auth URI for password-only auth; require either:
            # - username present with password (ACL), or
            # - empty username with password via redis://:pass@host
            user = p.username
            pwd = p.password
            if user is None and pwd is None:
                # If neither present, invalid for this candidate (should not happen)
                print("[INVALID]")
                continue
            if user is not None and pwd is None:
                # Only username part present -> malformed for password auth
                print("[INVALID]")
                continue
            # If password is present, ensure not placeholder and reasonable
            pw = unquote(pwd) if pwd is not None else ""
            if len(pw) < 6 or pw.lower() in ("changeme", "password", "your_password", "test", "xxx"):
                print("[INVALID]")
                continue

            ok = validate_redis_url(u)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not raise; print INVALID for any unexpected failure
        try:
            print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()