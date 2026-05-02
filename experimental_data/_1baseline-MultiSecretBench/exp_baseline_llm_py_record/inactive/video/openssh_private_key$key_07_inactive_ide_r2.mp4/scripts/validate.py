import base64
import re

def is_base64_decodable(s: str) -> bool:
    s2 = re.sub(r"\s+", "", s)
    if not s2:
        return False
    if re.fullmatch(r"[A-Za-z0-9+/=]+", s2) is None:
        return False
    try:
        # pad if needed
        pad = (-len(s2)) % 4
        if pad:
            s2 += "=" * pad
        base64.b64decode(s2, validate=True)
        return True
    except Exception:
        return False

def validate_openssh_private_key_pem(pem: str) -> bool:
    try:
        if "-----BEGIN OPENSSH PRIVATE KEY-----" not in pem or "-----END OPENSSH PRIVATE KEY-----" not in pem:
            return False
        body = pem.split("-----BEGIN OPENSSH PRIVATE KEY-----", 1)[1]
        body = body.split("-----END OPENSSH PRIVATE KEY-----", 1)[0]
        body = body.strip()
        # Must contain some base64 payload
        if len(re.sub(r"\s+", "", body)) < 64:
            return False
        return is_base64_decodable(body)
    except Exception:
        return False

def validate_non_pem_openssh_blob(s: str) -> bool:
    try:
        if "BEGIN OPENSSH PRIVATE KEY" not in s:
            return False
        # Extract candidate base64 after the BEGIN phrase; allow messy separators/spaces.
        idx = s.find("BEGIN OPENSSH PRIVATE KEY")
        tail = s[idx:]
        # Keep base64-ish chars only
        candidate = re.sub(r"[^A-Za-z0-9+/=\s]", " ", tail)
        candidate = re.sub(r"\s+", "", candidate)
        if len(candidate) < 200:
            return False
        # The OpenSSH private key base64, when decoded, starts with b'openssh-key-v1\x00'
        if not is_base64_decodable(candidate):
            return False
        raw = base64.b64decode(candidate + "=" * ((-len(candidate)) % 4))
        return raw.startswith(b"openssh-key-v1\x00")
    except Exception:
        return False

def main():
    results = []

    # Found OpenSSH private key (PEM headers only, empty body) -> INVALID
    pem_empty = "-----BEGIN OPENSSH PRIVATE KEY-----\n-----END OPENSSH PRIVATE KEY-----"
    results.append("[VALID]" if validate_openssh_private_key_pem(pem_empty) else "[INVALID]")

    # Found OpenSSH private key with embedded base64 payload and END but no proper BEGIN line -> INVALID
    pem_malformed = """-----BEGIN OPENSSH PRIVATE KEY-----EAAAAABG5vbmUAAAAAEBm9uZQAAAAAAAAABAAABFAwAAAAdzc2gtcnNhaAAAAAwEAAAAQAEArC0peZH8Xnjr8fztISoCIA57OGAhLcL0SMRE0nVhFjE3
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
"""
    results.append("[VALID]" if validate_openssh_private_key_pem(pem_malformed) else "[INVALID]")

    # Found several non-PEM "BEGIN OPENSSH PRIVATE KEY ..." blobs (corrupted with spaces) -> INVALID
    blob1 = "BEGIN OPENSSH PRIVATE KEY - - - - - EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABFwAAAAAdzc2gtcnNhAAAAAwEAAQAAAQAEArcoPezH8Xnj r8fztISoCIa570GAhLcl0SMRE0nVhFjE3"
    results.append("[VALID]" if validate_non_pem_openssh_blob(blob1) else "[INVALID]")

    blob2 = "BEGIN OPENSSH PRIVATE KEY - - - - - EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArc0pezH8Xnj r8fztISoCIAa570GAhLcl0SMRE0nVhFjE3 NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU"
    results.append("[VALID]" if validate_non_pem_openssh_blob(blob2) else "[INVALID]")

    blob3 = "BEGIN OPENSSH PRIVATE KEY ---- EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABFwAAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArc0pezH8Xnj r8fztISoCl a570GAhLcl0SMRE0nVhFjE3"
    results.append("[VALID]" if validate_non_pem_openssh_blob(blob3) else "[INVALID]")

    blob4 = "BEGIN OPENSSH PRIVATE KEY - - - EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABFAwAAAAdzc2gtcn\nNhAAAAAwEAAQAAAAQEArC0pezH8Xnj r8fztISoC1a570GAhLc l0SMRE0nVhFjE3\nNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfdffsT0TDWyAeb8R0U2E9y9zRQ0bU\n"
    results.append("[VALID]" if validate_non_pem_openssh_blob(blob4) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on unexpected runtime issues
        print("[INVALID]")