import base64
import binascii
import json
import re
import socket
import sys
from urllib.parse import urlparse

def _is_base64ish(s: str) -> bool:
    s2 = re.sub(r"\s+", "", s)
    if not s2:
        return False
    if re.fullmatch(r"[A-Za-z0-9+/=]+", s2) is None:
        return False
    try:
        base64.b64decode(s2, validate=True)
        return True
    except Exception:
        return False

def validate_openssh_private_key(pem_text: str) -> bool:
    try:
        begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
        end = "-----END OPENSSH PRIVATE KEY-----"
        if begin not in pem_text or end not in pem_text:
            return False
        body = pem_text.split(begin, 1)[1].split(end, 1)[0]
        body = body.strip()
        if not body:
            return False
        if not _is_base64ish(body):
            return False
        raw = base64.b64decode(re.sub(r"\s+", "", body), validate=True)
        return raw.startswith(b"openssh-key-v1\x00")
    except Exception:
        return False

def main():
    labels = []

    leaked_pem = (
        "-----BEGIN OPENSSH PRIVATE KEY-----\n"
        "b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn\n"
        "NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU\n"
        "4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQ\n"
        "U3MaeYPlWu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQ0jf0Zgj4pYNt3+j\n"
        "/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh\n"
        "ezJP0Q5Y9QAAA8jY7raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/0\n"
        "0hKgIhrns4YCEtyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41lV\n"
        "8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN\n"
        "uPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoeKPKqe/PCXyPW/I\n"
        "hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3pi0BJrFrU\n"
        "ldJf281g0gfwoqAgi965xP1IHjB6F7Mk85Dlj1AAAAAwEAAQAAAQAnMbekVKm0q4BiTBiN\n"
        "k1NRIZJhRSb27vLXTA0f3s1ubmrxp8104qoH7KLBmMZs06nhZnDV92c2ajkzmwiK0rgVEh\n"
        "zxya9Ibc0TvJw4JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYl59s/VGSghLq\n"
        "hA1Kv2j00zzlqyvj758fqoMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4\n"
        "q00cfgzSUsRa08z+i9LZrWNmfNj42UKpGynnM30oP7qYexGwd88riiTQw0o01hbj+pMMws\n"
        "nQXiRIiP3q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHHJDyUCIEf4wccHWz0mJ\n"
        "QD49sl1jMKWILe80KJxgPkn+gH6acPZeZwGDA41/oBBxVHM7B+fQGZjgRFhKsIQsal+CzW\n"
        "8WquQqfg75X9oDHdsv00HUbFgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+Gmtx\n"
        "6MBmIQsvj0Mxtg1j3hL0oCN25HWrohgAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D\n"
        "Ts09psDD7kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQazlHI0S9JD5\n"
        "3IYIRxZ8Bqtxw+K78N0ZDwyTVtl2qKGHlEPEaQgfS8gmimmF8jssamNaVQd26X3rLed+QR\n"
        "Z4pleIIMYjUJkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX80x72rd/CC0rU9IbXnnHeG4z\n"
        "faZH8k1tacyO5y0AAAAMd2FuZ2JpbkA0MDkwA0IDBAUGBw=\n"
        "-----END OPENSSH PRIVATE KEY-----"
    )

    try:
        if validate_openssh_private_key(leaked_pem):
            labels.append("[VALID]")
        else:
            labels.append("[INVALID]")
    except Exception:
        labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
        return

    for lab in labels:
        print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)