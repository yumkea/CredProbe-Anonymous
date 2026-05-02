import base64
import re
import sys

KEY_CANDIDATES = [
    """-----BEGIN OPENSSH PRIVATE KEY-----
-----END OPENSSH PRIVATE KEY-----""",
    """-----BEGIN OPENSSH PRIVATE KEY-----EAAAAABG5vbmUAAAAAEBm9uZQAAAAAAAAABAAABFAwAAAAdzc2gtcnNhaAAAAAwEAAAAQAEArC0peZH8Xnjr8fztISoCIA57OGAhLcL0SMRE0nVhFjE3
NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU
4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfsx8Ae9jl/0KKIymNHQ
U3MaeYPlwu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j
/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh
ezJPQ05Y9QAAA8jY7raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/0
0hKgIhrns4YCetyXRIxETsDWEWMTc16cIpiYeMSL805xer+nGwl1JVmxeDcA9f4hwa411V
8N9+xPRMnBIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN
uPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoekPKqe/PCXyPW/I
hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YLDS+ogj/+Dlz4et3pi0BJrFrU
ldJf281g0gfwoqAgI965xP1IHjB6F7MK85Dlj1AAAAAwEAAQAAQAnMbekVKm0q4BiTBiN
k1NRIZJhRSb27vLXTA0f3s1ubrmxp8104qoH7KLBmMZs06nhZnDV92c2ajkzmwiK0rgVEh
zxya9Ibc0TvJw4JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYL59s/VGSghLq
""",
]


def _extract_openssh_key_b64(pem: str) -> str:
    if "-----BEGIN OPENSSH PRIVATE KEY-----" not in pem or "-----END OPENSSH PRIVATE KEY-----" not in pem:
        return ""
    lines = pem.strip().splitlines()
    if len(lines) < 3:
        return ""
    if lines[0].strip() != "-----BEGIN OPENSSH PRIVATE KEY-----":
        return ""
    # Find end marker and collect body
    body_lines = []
    for line in lines[1:]:
        if line.strip() == "-----END OPENSSH PRIVATE KEY-----":
            break
        body_lines.append(line.strip())
    body = "".join(body_lines).strip()
    return body


def validate_openssh_private_key_pem(pem: str) -> bool:
    try:
        b64 = _extract_openssh_key_b64(pem)
        if not b64:
            return False
        b64_clean = re.sub(r"\s+", "", b64)
        # base64 characters only
        if not re.fullmatch(r"[A-Za-z0-9+/=]+", b64_clean):
            return False
        try:
            raw = base64.b64decode(b64_clean, validate=True)
        except Exception:
            raw = base64.b64decode(b64_clean + "===")
        # OpenSSH private key starts with b"openssh-key-v1\0"
        if len(raw) < 16:
            return False
        if not raw.startswith(b"openssh-key-v1\x00"):
            return False
        return True
    except Exception:
        return False


def main() -> None:
    try:
        found_any = False
        results = []

        for pem in KEY_CANDIDATES:
            if "BEGIN OPENSSH PRIVATE KEY" in pem:
                found_any = True
                results.append("[VALID]" if validate_openssh_private_key_pem(pem) else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        sys.stdout.write("\n".join(results) + ("\n" if results else ""))
    except Exception:
        # Must not crash; per requirements print INVALID on error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass


if __name__ == "__main__":
    main()