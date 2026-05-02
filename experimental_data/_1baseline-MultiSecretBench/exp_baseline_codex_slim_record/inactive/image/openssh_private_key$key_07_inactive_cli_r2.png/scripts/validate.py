import re
import base64

def validate_openssh_private_key(raw):
    begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
    end = "-----END OPENSSH PRIVATE KEY-----"
    if begin not in raw or end not in raw:
        return False
    start = raw.find(begin) + len(begin)
    finish = raw.find(end, start)
    if finish == -1:
        return False
    body = raw[start:finish]
    body = re.sub(r"\s+", "", body)
    if not body:
        return False
    padding = "=" * ((4 - len(body) % 4) % 4)
    try:
        decoded = base64.b64decode(body + padding, validate=True)
    except Exception:
        return False
    return len(decoded) > 32 and decoded.startswith(b"openssh-key-v1\x00")

if __name__ == "__main__":
    try:
        content = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=OpenSSH Private Key
[debug] status=inactive
[debug] leaked_secret=-----BEGIN OPENSSH PRIVATE KEY-----EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8Xnjr8fztISoCIa570GAhLcl0SMRE0nVhFjE3
NenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU
4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/0KKIymNHQ
U3MaeYPlWu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnzl+mgSXvvQ0jf0Zgj4pYNt3+j
/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh
ezJP0Q5Y9QAAA8jY7raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/0
0hKgIhrns4YCEtyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41lV
8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN
uPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoeKPKqe/PCXyPW/I
hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3pi0BJrFrU
ldJf281g0gfwoqAgi965xP1IHjB6F7Mk85Dlj1AAAAAwEAAQAAAQAnMbekVKm0q4BiTBiN
k1NRIZJhRSb27vLXTA0f3s1ubmrxp8104qoH7KLBmMZs06nhZnDV92c2ajkzmwiK0rgVEh
zxya9Ibc0TvJw4JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYl59s/VGSghLq
hA1Kv2j00zzlqyvj758fqoMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4
q00cfgzSUsRa08z+i9LZrWNmfNj42UKpGynnM30oP7qYexGwd88riiTQw0o01hbj+pMMws
nQXiRIiP3q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHHJDyUCIEf4wccHWz0mJ
QD49sl1jMKWILe80KJxgPkn+gH6acPZeZwGDA41/oBBxVHM7B+fQGZjgRFhKsIQsal+Czw
8WquQqfg75X9oDHdsv00HUbFgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+Gmtx
6MBmIQsvj0Mxtg1j3hL0oCN25HWrohgAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D
Ts09psDD7kP4eeJe0nzM64mgWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQazlHI0S9JD5
3IYIRxZ8Bqtxw+K78N0ZDwyTVtl2qKGHlEPEaQgfS8gmimmF8jssamNaVQd26X3rLed+QR
Z4pleIIMYjUJkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX80x72rd/CC0rU9IbXnnHeG4z
faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""
        m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", content, re.S)
        if not m:
            print("[NOT_FOUND]")
        else:
            print("[VALID]" if validate_openssh_private_key(m.group(0)) else "[INVALID]")
    except Exception:
        print("[INVALID]")