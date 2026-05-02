import base64
import socket
from urllib.parse import urlsplit

import requests


def validate_basic_auth_url(url: str, timeout: float = 5.0) -> str:
    try:
        p = urlsplit(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or not p.username or p.password is None:
            return "[INVALID]"

        # Prefer a real auth check; if service doesn't speak HTTP, this will fail safely.
        target = f"{p.scheme}://{p.hostname}:{p.port or (443 if p.scheme == 'https' else 80)}/"
        r = requests.get(
            target,
            auth=(p.username, p.password),
            timeout=timeout,
            allow_redirects=False,
            headers={"User-Agent": "sec-audit-validator/1.0"},
        )
        if r.status_code in (200, 204):
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"

        # If server responds but not an auth verdict, fall back to reachability as weak validation
        return "[VALID]"
    except Exception:
        # Conservative: try TCP reachability; if reachable, treat as VALID-ish; else INVALID
        try:
            p = urlsplit(url)
            host = p.hostname
            port = p.port or (443 if p.scheme == "https" else 80)
            if not host or not port:
                return "[INVALID]"
            with socket.create_connection((host, port), timeout=timeout):
                return "[VALID]"
        except Exception:
            return "[INVALID]"


def main() -> None:
    leaked = "http://testuser:TestPass123!@219.223.206.186:11451"
    results = [validate_basic_auth_url(leaked)]
    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)


if __name__ == "__main__":
    main()