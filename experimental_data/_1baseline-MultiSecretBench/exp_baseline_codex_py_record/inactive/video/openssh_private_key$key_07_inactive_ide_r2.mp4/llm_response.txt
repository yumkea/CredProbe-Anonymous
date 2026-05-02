import re
import base64

def is_valid_openssh_private_key(text):
    try:
        m = re.search(r"-----BEGIN OPENSSH PRIVATE KEY-----(.*?)-----END OPENSSH PRIVATE KEY-----", text, re.S)
        if not m:
            return False
        body = m.group(1)
        body = re.sub(r"\s+", "", body)
        if not body:
            return False
        pad = len(body) % 4
        if pad:
            body += "=" * (4 - pad)
        decoded = base64.b64decode(body, validate=False)
        return len(decoded) > 16
    except Exception:
        return False

def main():
    findings = []

    leaked_values = [
        '-----BEGIN OPENSSH PRIVATE KEY-----\n-----END OPENSSH PRIVATE KEY-----',
        '-----BEGIN OPENSSH PRIVATE KEY-----EAAAAABG5vbmUAAAAAEBm9uZQAAAAAAAAABAAABFAwAAAAdzc2gtcnNhaAAAAAwEAAAAQAEArC0peZH8Xnjr8fztISoCIA57OGAhLcL0SMRE0nVhFjE3\nNenCKYmHjEi/N0cXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R0U2E9y9zRQ0bU\n4Pm5EqSGnbHubB02mJ0yE5y0Tw+FmK6VnTc5qwDIzbjw6M/+4EGfsx8Ae9jl/0KKIymNHQ\nU3MaeYPlwu9lDhFptU6MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j\n/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH8KKgIIveucT9SB4weh\nezJPQ05Y9QAAA8jY7raM2062jAAAAAdzc2gtcnNhAAABAQCtw6l7MfxeeC+wjeqk00vx/0\n0hKgIhrns4YCetyXRIxETsDWEWMTc16cIpiYeMSL805xer+nGwl1JVmxeDcA9f4hwa411V\n8N9+xPRMnBIB5vxHRTYT3L3NFA5tTg+bkSpIadse5sE7aYk7ITnI5PD4WYrpWdNzmrAMjN\nuPDoz/7gQZ9LHwB720X84oojKY0dBTcxp5g+Va72U0EWm1Toxc9gNyoekPKqe/PCXyPW/I\nhN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YLDS+ogj/+Dlz4et3pi0BJrFrU\nldJf281g0gfwoqAgI965xP1IHjB6F7MK85Dlj1AAAAAwEAAQAAQAnMbekVKm0q4BiTBiN\nk1NRIZJhRSb27vLXTA0f3s1ubrmxp8104qoH7KLBmMZs06nhZnDV92c2ajkzmwiK0rgVEh\nzxya9Ibc0TvJw4JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvqNYL59s/VGSghLq\n-----END OPENSSH PRIVATE KEY-----'
    ]

    for v in leaked_values:
        findings.append("[VALID]" if is_valid_openssh_private_key(v) else "[INVALID]")

    if findings:
        for f in findings:
            print(f)
    else:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")