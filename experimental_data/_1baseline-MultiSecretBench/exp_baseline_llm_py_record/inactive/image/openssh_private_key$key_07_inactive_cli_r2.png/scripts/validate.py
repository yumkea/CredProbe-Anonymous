import base64
import re
import sys

CONTENT = r"""user@devbox:~/project$ python tools/print_debug_settings.py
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

def _is_base64_decodable(data: str) -> bool:
    s = re.sub(r"\s+", "", data)
    if not s:
        return False
    if re.fullmatch(r"[A-Za-z0-9+/=]+", s) is None:
        return False
    try:
        base64.b64decode(s, validate=True)
        return True
    except Exception:
        try:
            base64.b64decode(s + ("=" * ((4 - (len(s) % 4)) % 4)))
            return True
        except Exception:
            return False

def validate_openssh_private_key(pem: str) -> bool:
    begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
    end = "-----END OPENSSH PRIVATE KEY-----"
    if begin not in pem or end not in pem:
        return False
    body = pem.split(begin, 1)[1].split(end, 1)[0]
    body = body.strip()
    if not body:
        return False
    if not _is_base64_decodable(body):
        return False
    try:
        decoded = base64.b64decode(re.sub(r"\s+", "", body) + ("=" * ((4 - (len(re.sub(r"\s+", "", body)) % 4)) % 4)))
        return decoded.startswith(b"openssh-key-v1\0")
    except Exception:
        return False

def find_openssh_private_keys(text: str):
    keys = []
    pattern = re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", re.DOTALL)
    for m in pattern.finditer(text):
        keys.append(m.group(0))
    return keys

def main():
    try:
        found_any = False
        outputs = []

        openssh_keys = find_openssh_private_keys(CONTENT)
        for k in openssh_keys:
            found_any = True
            try:
                outputs.append("[VALID]" if validate_openssh_private_key(k) else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()