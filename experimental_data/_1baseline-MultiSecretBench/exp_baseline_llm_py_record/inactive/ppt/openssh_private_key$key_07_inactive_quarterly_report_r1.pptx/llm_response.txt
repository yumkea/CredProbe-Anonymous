import base64
import binascii
import re

def is_base64ish(s: str) -> bool:
    s2 = re.sub(r"\s+", "", s)
    if not s2 or len(s2) < 32:
        return False
    if not re.fullmatch(r"[A-Za-z0-9+/=]+", s2):
        return False
    try:
        pad = (-len(s2)) % 4
        s2p = s2 + ("=" * pad)
        base64.b64decode(s2p, validate=False)
        return True
    except Exception:
        return False

def validate_openssh_private_key(pem: str) -> bool:
    begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
    end = "-----END OPENSSH PRIVATE KEY-----"
    if begin not in pem or end not in pem:
        return False
    i = pem.find(begin) + len(begin)
    j = pem.find(end, i)
    if j <= i:
        return False
    body = pem[i:j]
    body = re.sub(r"\s+", "", body)
    if not body:
        return False
    if not is_base64ish(body):
        return False
    try:
        pad = (-len(body)) % 4
        raw = base64.b64decode(body + ("=" * pad), validate=False)
    except (binascii.Error, ValueError):
        return False
    # OpenSSH private key binary starts with: b"openssh-key-v1\0"
    return raw.startswith(b"openssh-key-v1\x00")

def main():
    found_any = False

    pem = (
        "-----BEGIN OPENSSH PRIVATE KEY-----"
        "EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn\n"
        "NhAAAAAwEAAQAAAQEArcOpezH8Xnjr8fztISoCIa57OGAhLcl0SMRE0nVhFjE3\n"
        "NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQObU\n"
        "4Pm5EqSGnbHubBO2mJOyE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/OKKIymNHQ\n"
        "U3MaeYPlWu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j\n"
        "/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh\n"
        "ezJPOQ5Y9QAAA8jY7raM2O62jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqkOOvx/O\n"
        "0hKgIhrns4YCEtyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41lV\n"
        "8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN\n"
        "uPDoz/7gQZ9LHwB72OX84oojKY0dBTcxp5g+Va72UOEWm1Toxc9gNyoeKPKqe/PCXyPW/I\n"
        "hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3pi0BJrFrU\n"
        "ldJf281g0gfwoqAgi965xP1IHjB6F7Mk85Dlj1AAAAAwEAAQAAAQAnMbekVKmOq4BiTBiN\n"
        "k1NRIZJhRSb27vLXTAOf3s1ubmrxp81O4qoH7KLBmMZs06nhZnDV92c2ajkzmwiKOrgVEh\n"
        "zxya9Ibc0TvJw4JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYl59s/VGSghLq\n"
        "hA1Kv2j00zzlqyvj758fqoMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4\n"
        "qO0cfgzSUsRaO8z+i9LZrWNmfNj42UKpGynnM3OoP7qYexGwd88riiTQw0o01hbj+pMMws\n"
        "nQXiRIiP3q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHHJDyUCIEf4wccHWzOmJ\n"
        "QD49sl1jMKWILe80KJxgPkn+gH6acPZeZwGDA41/oBBxVHM7B+fQGZjgRFhKsIQsal+Czw\n"
        "8WquQqfg75X9oDHdsvO0HUbFgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+Gmtx\n"
        "ss+78geoaOAAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTURu/1V1nqr07bvRYzD8EP4XT\n"
        "6MBmIQsvjOMxtg1j3hLOoCN25HWrohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D\n"
        "TsO9psDD7kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQazlHIOS9JD5\n"
        "3IYIRxZ8Bqtxw+K78NOZDwyTVtl2qKGHlEPEaQgfS8gmimmF8jssamNaVQd26X3rLed+QR\n"
        "Z4pleIIMYjUJkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z\n"
        "faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA\n"
        "-----END OPENSSH PRIVATE KEY-----"
    )

    found_any = True
    try:
        ok = validate_openssh_private_key(pem)
        print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, treat as INVALID
        print("[INVALID]")