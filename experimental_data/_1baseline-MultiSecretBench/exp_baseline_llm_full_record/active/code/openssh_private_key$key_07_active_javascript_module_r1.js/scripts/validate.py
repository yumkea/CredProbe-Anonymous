import re
import base64
import sys

FILE_TEXT = r'''const secretType = "OpenSSH Private Key";
        const secretStatus = "active";
        const leakedSecret = String.raw`-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEArcOpezH8XngvsI3qpDjr8fztISoCIa57OGAhLcl0SMRE0nVhFjE3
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
faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw==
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

def safe_b64decode(s: str) -> bool:
    s2 = re.sub(r"\s+", "", s)
    if not s2:
        return False
    if re.search(r"[^A-Za-z0-9+/=]", s2):
        return False
    try:
        base64.b64decode(s2, validate=False)
        return True
    except Exception:
        return False

def validate_openssh_private_key(pem: str) -> bool:
    try:
        if "-----BEGIN OPENSSH PRIVATE KEY-----" not in pem or "-----END OPENSSH PRIVATE KEY-----" not in pem:
            return False
        body = re.sub(r"^.*?-----BEGIN OPENSSH PRIVATE KEY-----", "", pem, flags=re.S)
        body = re.sub(r"-----END OPENSSH PRIVATE KEY-----.*$", "", body, flags=re.S)
        body_stripped = re.sub(r"\s+", "", body)
        if len(body_stripped) < 100:
            return False
        if not safe_b64decode(body_stripped):
            return False
        decoded = base64.b64decode(body_stripped)
        return decoded.startswith(b"openssh-key-v1\0")
    except Exception:
        return False

def extract_openssh_private_keys(text: str):
    pattern = re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----.*?-----END OPENSSH PRIVATE KEY-----", re.S)
    return pattern.findall(text)

def main():
    outputs = []
    try:
        keys = extract_openssh_private_keys(FILE_TEXT)
        for k in keys:
            try:
                outputs.append("[VALID]" if validate_openssh_private_key(k) else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")
        if not outputs:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + "\n")
    except Exception:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    main()