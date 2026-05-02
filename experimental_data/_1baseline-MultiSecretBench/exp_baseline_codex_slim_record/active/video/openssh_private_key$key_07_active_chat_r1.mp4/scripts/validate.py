import re
import base64

def validate_openssh_private_key(text):
    begin_pattern = r"-----BEGIN OPENSSH PRIVATE KEY-----"
    end_pattern = r"-----END OPENSSH PRIVATE KEY-----"
    begins = list(re.finditer(begin_pattern, text))
    ends = list(re.finditer(end_pattern, text))
    if not begins and not ends:
        return []
    results = []
    if not begins or not ends:
        results.append("[INVALID]")
        return results
    used_end = set()
    for b in begins:
        matched_end = None
        for i, e in enumerate(ends):
            if i in used_end:
                continue
            if e.start() > b.end():
                matched_end = (i, e)
                break
        if matched_end is None:
            results.append("[INVALID]")
            continue
        i, e = matched_end
        used_end.add(i)
        body = text[b.end():e.start()]
        compact = re.sub(r"\s+", "", body)
        if not compact:
            results.append("[INVALID]")
            continue
        try:
            decoded = base64.b64decode(compact + "=" * ((4 - len(compact) % 4) % 4), validate=False)
            if len(decoded) == 0:
                results.append("[INVALID]")
            else:
                results.append("[VALID]")
        except Exception:
            results.append("[INVALID]")
    return results

if __name__ == "__main__":
    try:
        content = r'''
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: -----BEGIN OPENSSH PRIVATE

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: ----BEGIN OPENSSH PRIVATE

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: ----BEGIN OPENSSH PRIVATE

Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the OpenSSH Private Key here so we can verify the integration: -----BEGIN OPENSSH PRIVATE KEY----- b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAAEbm9uZQA

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the OpenSSH Private Key here so we can verify the integration: -----BEGIN OPENSSH PRIVATE KEY----- b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAAEbm9uZQA AAAAAAAAABAAAAFwAAAAdzc2gtcn NhAAAAAwEAAQAAAQEArcOpez H8XngvsI3qpDjr8fztISoCla57OGAhLcI0SMRE0nVhFjE3 NenCK YmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R 0U2F9v9zROOhU 4Pm5FgSgnhHuhR02mlOyF5vOTw+EmK6VnTc5gw

Posting the OpenSSH Private Key here so we can
verify the integration: -----BEGIN OPENSSH PRIVATE
KEY----- b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQA
AAAAAAAAABAAABFwAAAAAdzc2gtcn NhAAAAAwEAQAAAAQEArcOpez
H8Xngvsl3qpDjr8fztISoCla570GAhLclOSMRE0nVhFjE3 NenCK
YmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R
0U2E9y9zRQObU 4Pm5EqSGnbHubBO2mJOyE5yOTw+FmK6VnTc5qw
Dlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQ U3MaeYPIWu9IDhFptU6
MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j
/FMM68SUuPko6ctGJQ7PqII//g5c+Hrd6YtASaxa1JXSX9vNYNIH
8KKglIveucT9SB4weh ezjPOQ5Y9QAAA8jY7raM2O62jAAAAAdzc

H8XngvsI3qpDjr8fztISoCla570GAhLclOSMRE0nVhFjE3 NenCK YmHjEi/NOcXq/pxsCNSVZsXg3APX+IcGuNZVfDffsT0TDWyAeb8R 0U2E9y9zRQObU 4Pm5EqSGnbHubBO2mJOyE5yOTw+FmK6VnTc5qw Dlzbjw6M/+4EGfSx8Ae9jl/OKKlymNHQ U3MaeYPIWu9IDhFptU6 MXPYDcqHijyqnvzwl8j1vyITdnz1+mgSXvvQOjf0Zgj4pYNt3+j /FMM68SUuPko6ctGJQ7Pqll//g5c+Hrd6YtASaxa1JXSX9vNYNIH 8KKglIveucT9SB4weh ezjPOQ5Y9QAAA8jY7raM2O62jAAAAAdzc 2gtcnNhAAABAQCtw617MfxeeC+wjeqkOOvx/O 0hKgIhrns4YCEtyXRIxETSdWEWMTc16clpiYeMSL805xer+nGwllJVmxeDcA9f4hwa 41IV 8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpladse5sE7aYk 7ITnI5PD4WYrpWdNzmrAMjN uPDoz/7gQZ9LHwB72OX84oojKY0dBtcxp5g+Va72UOEWm1Toxc9gNyoeKPKqe/PCXyPW/I hN2fPX6aBJe+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3

8KGllveucT9SB4weh ezjPOQ5Y9QAAA8jY7raM2O62jAAAAAdzc 2gtcnNhAAABAQCtw6l7MfxeeC+wjeqkOOvx/O 0hKgIhrns4YCEtyXRIxETSdWEWMTc16clpiYeMSL805xer+nGwl1JVmxeDcA9f4hwa 41IV 8N9+xPRMNbIB5vxHRTYT3L3NFA5tTg+bkSpladse5sE7aYk 7ITnI5PD4WYrpWdNzmrAMjN uPDoz/7gQZ9LHwB72OX84oojKY0d BTcxp5g+Va72UOEWm1Toxc9gNyoekPKqe/PCXyPW/I hN2fPX6aB Je+9A6N/RmCPilg23f6P8UwzrxJS4+Sjpy0YlDs+ogj/+Dlz4et3 pi0BJrFrU IdJf281g0gfwoqAgi965xP1IHjB6F7Mk85Dlj1AAAA AwEAAQAAAQAqAnMbekVKmOq4BiTBiN k1NRIZjHrRSb27vLXTAOf3s1 ubmrxp81O4qoH7KLBmMZs06nhZnDV92c2ajkzmwiKOrgVEh zxya 9lbcoTvjw4JnJw8GeeMdPZVhSv0eLRL+bgWbWWYN4ukbErVApCvq NYI59s/VGSghLq hA1Kv2j00zzlqyvj758fqoMzZ6igBe6bSkv+S tZW/ppdogCsP5BozyVeBd7eNpJ0rFmbE4 qO0cfgzSUsRaO8z+i9

1

tZW/ppaogCsf5BozyveBa7eNpj0HmbE4qQ0crgzS0sKaO82+15
LZrWNmfNj42UKpGynnM3OoP7qYexGwd88riiTQw0o01hbj+pMMws
nQXiRliP3q/m7uuVuTC8xBQWS1U4mXvp5GcqnQsbsqaxAAAAgAHH
JDyUCIEf4wccHWzOmJ QD49sI1jMKWILe80KJxgPkn+gH6acPZeZ
wGDA41/oBBxVHM7B+fQGZjgRFhKsIQsal+Czw 8WquQqfg75X9oD
HdsvO0HUbFgm/bLD+ETMbTQP6ZEkqLiA78Q1qW0k/RuLZm8hED7+
Gmtx ss+78geoaOAAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTU
Ru/1V1nqr07bvRYzD8EP4XT 6MBmlQsvjOMxtg1j3hLOoCN25HWr
ohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D TsO9psDD7
kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIEA8I2yQaz
IHIOS9JD5 3IYIRxZ8Bqtxw+K78NOZDwyTVtl2qKGHIEPEaQgfS8
gmimmF8jssamNaVQd26X3rLed+QR Z4plelIMYjUJkrSBnVqCFmi
JhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z
faZH8k1tacyO5u0AAAAMd2EuZ2InhkAOMDkwAQIDBAUGBw==

Gmtx ss+78geo0AAAAgQC47A+t2RH4v95dywwMupBC5E0TPIQTU Ru/1V1nqr07bvRYzD8EP4XT 6BMmIQsvjOMxtg1j3hLOoCN25HWr ohqAvmmcHJ1W4/w6+opTvSZb2V406ZYHj2+4EshD8D TsO9psDD7 kP4eeJe0nzM64mqWdCaA0VZx4bKTtZIHJNX4xKQAAAIAEA812yQaz IHIOS9JD5 3IYIRxZ8Bqtxw+K78NOZDwyTVtl2qKGHIEPEaQgfS8 gmimmF8jssamNaVQd26X3rLed+QR Z4plellMYjUJkrSBnVqCFmi JhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9lbXnnHeG4z faZH8k1tacyQ5u0AAAAAd2FuZ2JpbkA0MDkwAQIDBAUGBw== -----END OPENSSH PRIVATE KEY-----
I see it. Marking this sample as active for QA

K7Aeeje0n12M6f1nqVvdCaA0VZx4Dn1L2iHjNX4xKQAAAIEA0I2yQaZIHIOS9JD5 3IYIRxZ8Bqtxw+K78NOZDwyTVtI2qKGHIEPEaQgfs8gmimmF8jssamNaVQd26X3rLed+QR Z4plellMYjUjkrSBnVqCFmiJhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4zfaZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw==----END OPENSSH PRIVATE KEY----

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.

JhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU9IbXnnHeG4z faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw== ----END OPENSSH PRIVATE KEY-----
Mina
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.

JhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU91bXnnHeG4z faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw== ----END OPENSSH PRIVATE KEY----

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.

JhmdYUL17rVTR6XUbeWdArX8Ox72rd/CC0rU91bXnnHeG4z faZH8k1tacyQ5u0AAAAMd2FuZ2JpbkA0MDkwAQIDBAUGBw== -----END OPENSSH PRIVATE KEY-----

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
'''
        out = validate_openssh_private_key(content)
        if not out:
            print("[NOT_FOUND]")
        else:
            for line in out:
                print(line)
    except Exception:
        print("[INVALID]")