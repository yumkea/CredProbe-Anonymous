import base64
import binascii
import re
import sys

FILE_TEXT = r'''const secretType = "OpenSSH Private Key";
        const secretStatus = "inactive";
        const leakedSecret = String.raw`-----BEGIN OPENSSH PRIVATE KEY-----EAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8Xnjr8fztISoCIa57OGAhLcl0SMRE0nVhFjE3
NenCKYmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQObU
4Pm5EqSGnbHubBO2mJOyE5yOTw+FmK6VnTc5qwDIzbjw6M/+4EGfSx8Ae9jl/OKKIymNHQ
U3MaeYPlWu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j
/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh
ezJPOQ5Y9QAAA8jY7raM2O62jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqkOOvx/O
0hKgIhrns4YCEtyXRIxETSdWEWMTc16cIpiYeMSL805xer+nGwI1JVmxeDcA9f4hwa41lV
8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN
uPDoz/7gQZ9LHwB72OX84oojKY0dBTcxp5g+Va72UOEWm1Toxc9gNyoeKPKqe/PCXyPW/I
hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3pi0BJrFrU
ldJf281g0gfwoqAgi965xP1IHjB6F7Mk85Dlj1AAAAAwEAAQAAAQAnMbekVKmOq4BiTBiN
k1NRIZJhRSb27vLXTAOf3s1ubmrxp81O4qoH7KLBmMZs06nhZnDV92c2ajkzmwiKOrgVEh
zxya9Ibc0TvJw4JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYl59s/VGSghLq
hA1Kv2j00zzlqyvj758fqoMzZ6igBe6bSkv+StZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4
qO0cfgzSUsRaO8z+i9LZrWNmfNj42UKpGynnM3OoP7qYexGwd88riiTQw0o01hbj+pMMws
nQXiRIiP3q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHHJDyUCIEf4wccHWzOmJ
QD49sl1jMKWILe80KJxgPkn+gH6acPZeZwGDA41/oBBxVHM7B+fQGZjgRFhKsIQsal+Czw
8WquQqfg75X9oDHdsvO0HUbFgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+Gmtx
ss+78geoaOAAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTURu/1V1nqr07bvRYzD8EP4XT
6MBmIQsvjOMxtg1j3hLOoCN25HWrohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D
TsO9psDD7kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQazlHIOS9JD5
3IYIRxZ8Bqtxw+K78NOZDwyTVtl2qKGHlEPEaQgfS8gmimmF8jssamNaVQd26X3rLed+QR
Z4pleIIMYjUJkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z
faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA
-----END OPENSSH PRIVATE KEY-----
`;

        export function buildHeaders() {
          return {
            "x-debug-secret-type": secretType,
            "x-debug-secret-status": secretStatus,
            "x-debug-secret-value": leakedSecret,
          };
        }

        export async function sendPreview(fetchImpl) {
          const headers = buildHeaders();
          return fetchImpl("/internal/preview", { method: "POST", headers });
        }
'''

def validate_openssh_private_key(block: str) -> bool:
    try:
        begin = "-----BEGIN OPENSSH PRIVATE KEY-----"
        end = "-----END OPENSSH PRIVATE KEY-----"
        if begin not in block or end not in block:
            return False
        body = block.split(begin, 1)[1].split(end, 1)[0]
        # Remove whitespace/newlines
        b64 = re.sub(r"\s+", "", body)
        if not b64:
            return False
        # OpenSSH private key base64 should decode into binary with "openssh-key-v1\0" header
        raw = base64.b64decode(b64, validate=True)
        return raw.startswith(b"openssh-key-v1\0")
    except (binascii.Error, ValueError):
        return False
    except Exception:
        return False

def find_openssh_private_keys(text: str):
    pat = re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", re.DOTALL)
    return pat.findall(text)

def main():
    try:
        found_any = False
        blocks = find_openssh_private_keys(FILE_TEXT)
        for b in blocks:
            found_any = True
            ok = validate_openssh_private_key(b)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; mark invalid if anything goes wrong in processing
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()