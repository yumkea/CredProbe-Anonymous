import re
import base64
import binascii

def _clean_key_material(s: str) -> str:
    s = s.replace("\r", "").strip()
    s = re.sub(r"-----BEGIN [^-]+-----", "", s)
    s = re.sub(r"-----END [^-]+-----", "", s)
    s = s.replace(" ", "").replace("\n", "")
    return s

def validate_openssh_private_key_blob(s: str) -> bool:
    try:
        if "BEGIN OPENSSH PRIVATE KEY" in s and "END OPENSSH PRIVATE KEY" in s:
            # If it's the proper PEM markers, ensure body is base64-decodable (can be empty => invalid)
            body = _clean_key_material(s)
            if not body:
                return False
            try:
                decoded = base64.b64decode(body + "==", validate=False)
            except binascii.Error:
                return False
            return decoded.startswith(b"openssh-key-v1\x00")
        # Sometimes stored without PEM markers but still contains the distinctive header text
        if "BEGIN OPENSSH PRIVATE KEY" in s:
            # Heuristic: try to extract a plausible base64 blob that starts with "b3BlbnNzaC1rZXktdjEAAA"
            # (base64 of "openssh-key-v1\0" prefix)
            s2 = s.replace("\r", "")
            s2 = re.sub(r"[^A-Za-z0-9+/=\n ]", " ", s2)
            s2 = s2.replace(" ", "").replace("\n", "")
            m = re.search(r"(b3BlbnNzaC1rZXktdjEAAA[A-Za-z0-9+/=]{20,})", s2)
            if not m:
                return False
            b64 = m.group(1)
            try:
                decoded = base64.b64decode(b64 + "==", validate=False)
            except binascii.Error:
                return False
            return decoded.startswith(b"openssh-key-v1\x00")
        return False
    except Exception:
        return False

def main():
    secrets = [
        # From the file: empty PEM markers only
        """-----BEGIN OPENSSH PRIVATE KEY-----
-----END OPENSSH PRIVATE KEY-----""",
        # From the file: a larger PEM with inline payload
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
-----END OPENSSH PRIVATE KEY-----""",
        # From the file: non-PEM "BEGIN OPENSSH PRIVATE KEY ..." joined string variant
        "BEGIN OPENSSH PRIVATE KEY - - - - - EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABFwAAAAAdzc2gtcnNhAAAAAwEAAQAAAQAEArcoPezH8Xnj r8fztISoCIa570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQU3MaeYP1Wu9lDhFptU6MXPYDcqHijyqnvzwI8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehezJP0Q5Y9QAAA8j Y7 raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/00hKgIhrns4YCetyXRIxETsdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41LV8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwB720X84oojKY0dBTCxp5g+Va72U0EWm1Toxc9gNyoeKPQqe/PCXyPW/IhN2fPX6aBJe+9A6N/RmCPilg23f6P8UwrzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3pi0BJrFrU1dJf281g0gfwoqAgi965xP1THiB6F7Mk85D1i1AAAAwFA0AAAAQAnMbekVKm0q4BiTBiN",
        # Other joined-string variants in file (likely same underlying key material but malformed by spaces)
        "BEGIN OPENSSH PRIVATE KEY - - - - - EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABFwAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArc0pezH8Xnj r8fztISoCIAa570GAhLcl0SMRE0nVhFjE3 NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU 4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jL/0KKIymNHQ U3MaeYPlWu9lDhFptU6MXPYDcqHijyqnvzwz8jlvyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j /FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh ezJP0Q5Y9QAAA8jY7 raM2062jAAAAAdzc2gtcnNhAAABAQCTw6l7MfxeeC+wjeqk00vx/0 0hKgIhrns4YCetyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41LV 8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN uPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoekPKqe/PCXyPW/I hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3pi0BJrFrU 1dJf281a0gfw0gAgq965XP1THiB6F7Mk85D1i1AAAAAwFAA0AAAAAnMbekVKm0q4BiTRiN",
        "BEGIN OPENSSH PRIVATE KEY ---- EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABFwAAAAAdzc2gtcnNhAAAAAwEAAQAAAQEArc0pezH8Xnj r8fztISoCl a570GAhLcl0SMRE0nVhFjE3NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jL/0KKIymNHQU3MaeYPlWu9lDhFptU6MXPYDcqHi jyqnvzw l8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4wehezJP0Q5Y9QAAA8j Y7 raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/00hKgIhrns4YCetyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa411V8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjNuPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoekPKqe/PCXyPW/IhN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrU1dJf281a0gfw0gAgq965xP1THiB6F7Mk85D1i1AAAAAwFAA0AAAAAnMbekVKm0q4BiTRiN",
        "BEGIN OPENSSH PRIVATE KEY - - - EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABFAwAAAAdzc2gtcn\nNhAAAAAwEAAQAAAAQEArC0pezH8Xnj r8fztISoC1a570GAhLc l0SMRE0nVhFjE3\nNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfdffsT0TDWyAeb8R0U2E9y9zRQ0bU\n4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9j l/0KKIymNHQ\nU3MaeYP1Wu9lDhFptU6MXPYDcqHijyqnvzwI8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j\n/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh\nezJPQ05Y9QAAA8j Y7raM2062jAAAAAadzc2gtcnNhAAABAQCTw6l7MfxeeC+wjeqk00vx/0\n0hKgIHrns4YCetyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa411V\n8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN\nuPDoz/7gQZ9LHwB720X84ooj KY0dBTCxp5g+Va72U0EWm1Toxc9gNyoeKPQqe/PCXyPW/I\nhN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YLDs+ogj/+Dlz4et3pi0BJrFrU\nldJf281g0gfwoqAgI965xP1IHjB6F7Mk85DLj 1AAAAAwEAAQAAAAQAnMbekVKm0q4BiTB1N",
    ]

    found_any = False
    for s in secrets:
        found_any = True
        try:
            ok = validate_openssh_private_key_blob(s)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; no [ERROR] output.
        print("[INVALID]")