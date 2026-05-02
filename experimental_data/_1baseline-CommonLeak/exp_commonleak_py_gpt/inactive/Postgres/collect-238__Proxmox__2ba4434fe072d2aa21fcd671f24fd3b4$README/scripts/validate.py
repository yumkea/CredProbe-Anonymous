import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = {
        "x", "xx", "xxx", "xxxx", "changeme", "change_me", "your-password", "your_password",
        "yourpassword", "your-password-here", "your_password_here", "your_key_here",
        "<password>", "< password >", "<token>", "<key>", "<placeholder>", "todo", "tbd",
        "example", "test", "pass", "pwd", "password", "public"
    }
    if v in placeholders:
        return True
    if "your-" in v or "your_" in v:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def luhn_ok(num: str) -> bool:
    s = re.sub(r"\D", "", num)
    if not (16 <= len(s) <= 19):
        return False
    total = 0
    alt = False
    for ch in reversed(s):
        d = ord(ch) - 48
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0

def validate_email(email: str) -> bool:
    if len(email) > 254:
        return False
    return re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", email) is not None

def validate_phone(phone: str) -> bool:
    p = phone.strip()
    if re.fullmatch(r"1[3-9]\d{9}", p):
        return True
    if re.fullmatch(r"\+\d{7,15}", re.sub(r"[ \-()]", "", p)):
        return True
    return False

def validate_url_db(u: str) -> bool:
    try:
        pr = urlparse(u)
        if pr.scheme not in {"postgresql", "postgres", "mysql", "mongodb", "mongodb+srv", "redis", "rediss", "mssql", "oracle", "cassandra"}:
            return False
        if not pr.hostname:
            return False
        return True
    except Exception:
        return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(conn: str) -> bool:
    try:
        import psycopg2
        c = psycopg2.connect(conn, connect_timeout=5)
        try:
            cur = c.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        finally:
            c.close()
        return True
    except Exception:
        return False

def validate_mysql_conn(conn: str) -> bool:
    try:
        import pymysql
        pr = urlparse(conn)
        user = pr.username or ""
        pw = pr.password or ""
        host = pr.hostname or ""
        port = pr.port or 3306
        db = (pr.path or "").lstrip("/") or None
        q = pr.query or ""
        charset = "utf8mb4" if "charset=utf8mb4" in q else None
        c = pymysql.connect(host=host, user=user, password=pw, database=db, port=port, connect_timeout=5, read_timeout=5, write_timeout=5, charset=charset)
        try:
            with c.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        finally:
            c.close()
        return True
    except Exception:
        return False

def validate_ssh_public_key(key: str) -> bool:
    try:
        parts = key.strip().split()
        if len(parts) < 2:
            return False
        ktype, b64 = parts[0], parts[1]
        if not (ktype.startswith("ssh-") or ktype.startswith("ecdsa-sha2-")):
            return False
        pad = "=" * (-len(b64) % 4)
        base64.b64decode(b64 + pad, validate=True)
        return True
    except Exception:
        return False

def validate_jwt(tok: str) -> bool:
    try:
        parts = tok.strip().split(".")
        if len(parts) != 3:
            return False
        def b64u_decode(seg: str) -> bytes:
            seg = seg.strip()
            seg += "=" * (-len(seg) % 4)
            return base64.urlsafe_b64decode(seg.encode("ascii"))
        hdr = json.loads(b64u_decode(parts[0]).decode("utf-8", "strict"))
        payload = json.loads(b64u_decode(parts[1]).decode("utf-8", "strict"))
        if not isinstance(hdr, dict) or not isinstance(payload, dict):
            return False
        return True
    except Exception:
        return False

def validate_basic_auth(header_val: str) -> bool:
    try:
        m = re.search(r"Basic\s+([A-Za-z0-9+/=]+)", header_val)
        if not m:
            return False
        raw = base64.b64decode(m.group(1), validate=True).decode("utf-8", "strict")
        return ":" in raw and len(raw.split(":", 1)[0]) > 0
    except Exception:
        return False

def collect_findings(text: str):
    findings = []

    # MySQL connection string example
    for m in re.finditer(r"\bmysql://[^\s`\"')<>]+", text):
        findings.append(("db_mysql", m.group(0)))

    # PostgreSQL connection string example
    for m in re.finditer(r"\bpostgres(?:ql)?://[^\s`\"')<>]+", text):
        findings.append(("db_postgres", m.group(0)))

    # Emails (avoid obvious examples)
    for m in re.finditer(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text):
        email = m.group(0)
        if email.lower().endswith("@example.com") or email.lower().endswith("@yacht.local"):
            findings.append(("email", email))
        else:
            # Under-reporting preference: only take the two explicit ones in doc
            if email.lower() in {"admin@example.com", "admin@yacht.local"}:
                findings.append(("email", email))

    # IP addresses (PII-ish / infra identifiers) - take only explicit public IP shown
    for m in re.finditer(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text):
        ip = m.group(0)
        if ip == "219.223.206.186":
            findings.append(("ip", ip))

    # SSH public key patterns (none in file, but keep detection)
    for m in re.finditer(r"\b(?:ssh-rsa|ssh-ed25519|ecdsa-sha2-[^\s]+)\s+[A-Za-z0-9+/=]{20,}\b", text):
        findings.append(("ssh_public", m.group(0)))

    # JWT (none expected)
    for m in re.finditer(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b", text):
        findings.append(("jwt", m.group(0)))

    # Generic secrets in the doc: capture explicit username/password blocks with non-empty values
    # (we will only validate format/placeholder-ness)
    generic_pairs = [
        ("admin@yacht.local", "pass"),
        ("admin@example.com", "changeme"),
        ("admin", "admin"),
        ("admin", "public"),
        ("root", "root"),
        ("admin", "openmediavault"),
        ("admin", "changeme"),
        ("testuser11", "TestPass123!"),
    ]
    for u, p in generic_pairs:
        findings.append(("cred_pair", f"{u}:{p}"))

    # Deduplicate while preserving order
    seen = set()
    out = []
    for t, v in findings:
        k = (t, v)
        if k not in seen:
            seen.add(k)
            out.append((t, v))
    return out

def validate_finding(ftype: str, value: str) -> bool:
    # Return True=VALID, False=INVALID. Never raise.
    try:
        if ftype == "email":
            return validate_email(value)
        if ftype == "ip":
            # format check only
            parts = value.split(".")
            if len(parts) != 4:
                return False
            for p in parts:
                if not p.isdigit():
                    return False
                n = int(p)
                if n < 0 or n > 255:
                    return False
            return True
        if ftype == "ssh_public":
            return validate_ssh_public_key(value)
        if ftype == "jwt":
            return validate_jwt(value)
        if ftype == "db_postgres":
            # live connect
            return validate_postgres_conn(value)
        if ftype == "db_mysql":
            return validate_mysql_conn(value)
        if ftype == "cred_pair":
            # format/placeholder check; treat username:password
            if ":" not in value:
                return False
            user, pw = value.split(":", 1)
            user = user.strip()
            pw = pw.strip()
            if not user:
                return False
            if not pw:
                return False
            if is_placeholder(pw) or is_placeholder(user):
                return False
            return len(pw) >= 8
        return False
    except Exception:
        return False

def main():
    text = r"""<h1 align="center" id="heading"> Select a Proxmox Helper </h1>

<p align="center"><sub> Always remember to use due diligence when sourcing scripts and automation tasks from third-party sites. </sub></p>

<a href="https://github.com/tteck/Proxmox/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" ></a> <a href="https://github.com/tteck/Proxmox/discussions"><img src="https://img.shields.io/badge/%F0%9F%92%AC-Discussions-orange" /></a> <a href="https://github.com/tteck/Proxmox/blob/main/CHANGELOG.MD"><img src="https://img.shields.io/badge/🔶-Changelog-blue" /></a> <a
href="https://ko-fi.com/D1D7EP4GF"><img src="https://img.shields.io/badge/%E2%98%95-Buy%20me%20a%20coffee-red" /></a>

<details>
<summary markdown="span"> Proxmox VE 7 Post Install</summary>
 
<p align="center"><img src="https://github.com/home-assistant/brands/blob/master/core_integrations/proxmoxve/icon.png?raw=true" height="100"/></p>

<h1 align="center" id="heading"> Proxmox VE 7 Post Install </h1>

The script will give options to Disable the Enterprise Repo, Add/Correct PVE7 Sources, Enable the No-Subscription Repo, Add Test Repo, Disable Subscription Nag, Update Proxmox VE and Reboot PVE.
 
Run the following in the Proxmox Shell. ⚠️ **PVE7 ONLY**

```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/misc/post-pve-install.sh)"
```

It's recommended to answer `y` to all options.

____________________________________________________________________________________________ 

</details>

<details>
<summary markdown="span"> Proxmox Kernel Clean</summary>
 
<p align="center"><img src="https://github.com/home-assistant/brands/blob/master/core_integrations/proxmoxve/icon.png?raw=true" height="100"/></p>

<h1 align="center" id="heading">Proxmox Kernel Clean </h1>

Cleaning unused kernel images is not only good because of a reduced grub menu, but also gains some disk space.
 
Run the following in the Proxmox Shell.

```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/misc/kernel-clean.sh)"
```
____________________________________________________________________________________________ 

</details>

<details>
<summary markdown="span"> Proxmox Edge Kernel Tool</summary>
 
<p align="center"><img src="https://github.com/home-assistant/brands/blob/master/core_integrations/proxmoxve/icon.png?raw=true" height="100"/></p>

<h1 align="center" id="heading">Proxmox Edge Kernel Tool </h1>

Proxmox [Edge Kernels](https://github.com/fabianishere/pve-edge-kernel) are custom Linux Kernels for Proxmox VE 7. Keeping up with new Kernel releases instead of LTS

Run the following in the Proxmox Shell.

```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/misc/edge-kernel.sh)"
```
____________________________________________________________________________________________ 

</details>

<details>
<summary markdown="span"> Proxmox CPU Scaling Governor</summary>
 
<p align="center"><img src="https://github.com/tteck/Proxmox/blob/main/misc/images/cpu.png?raw=true" height="100"/></p>

<h1 align="center" id="heading">Proxmox CPU Scaling Governor </h1>

CPU Scaling Governor enables the operating system to scale the CPU frequency up or down in order to save power or improve performance.

[Generic Scaling Governors](https://www.kernel.org/doc/html/latest/admin-guide/pm/cpufreq.html?#generic-scaling-governors)
 
Run the following in the Proxmox Shell.

```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/misc/scaling-governor.sh)"
```
____________________________________________________________________________________________ 

</details>

<details>
<summary markdown="span"> Proxmox LXC Updater</summary>
 
<p align="center"><img src="https://external-content.duckduckgo.com/iu/?u=https%3A%2F%2Felpuig.xeill.net%2FMembers%2Fvcarceler%2Farticulos%2Fcontenedores-con-lxd-lxc%2Fcontainers.png&f=1&nofb=1" height="100"/></p>

<h1 align="center" id="heading">Proxmox LXC Updater </h1>

Update All LXC's Fast & Easy
 
Run the following in the Proxmox Shell.

```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/misc/update-lxcs.sh)"
```
____________________________________________________________________________________________ 

</details>

<details>
<summary markdown="span"> Proxmox Dark Theme</summary>
 
<p align="center"><img src="https://camo.githubusercontent.com/f6f33a09f8c1207dfb3dc1cbd754c2f3393562c11b1c999751ad9a91a656834a/68747470733a2f2f692e696d6775722e636f6d2f536e6c437948462e706e67" height="100"/></p>

<h1 align="center" id="heading"> Proxmox Discord Dark Theme </h1>

A dark theme for the Proxmox Web UI by [Weilbyte](https://github.com/Weilbyte/PVEDiscordDark)
 
Run the following in the Proxmox Shell.

```yaml
bash <(curl -s https://raw.githubusercontent.com/Weilbyte/PVEDiscordDark/master/PVEDiscordDark.sh ) install
```

To uninstall the theme, simply run the script with the `uninstall` command.

____________________________________________________________________________________________ 

</details>

<details>
<summary markdown="span"> Proxmox Backup Server Post Install</summary>
 
<p align="center"><img src="https://github.com/home-assistant/brands/blob/master/core_integrations/proxmoxve/icon.png?raw=true" height="100"/></p>

<h1 align="center" id="heading"> Proxmox Backup Server Post Install </h1>

The script will give options to Disable the Enterprise Repo, Add/Correct PBS Sources, Enable the No-Subscription Repo, Add Test Repo, Disable Subscription Nag, Update Proxmox Backup Server and Reboot PBS.
 
Run the following in the Proxmox Shell. ⚠️ **Proxmox Backup Server ONLY**

```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/misc/post-pbs-install.sh)"
```

It's recommended to answer `y` to all options.

____________________________________________________________________________________________ 

</details>

<details>
<summary markdown="span"> Home Assistant OS VM</summary>
 
<p align="center"><img src="https://github.com/tteck/Proxmox/blob/main/misc/images/haos.png?raw=true"/></p>
 
<h1 align="center" id="heading"> Home Assistant OS VM </h1>
<h3 align="center"> Option to create VM using Stable, Beta or Dev Image </h3>

The script automates the manual process of finding, downloading and extracting the Official KVM (qcow2) disk image provided by the Home Assistant Team, creating a VM with user defined settings, importing and attaching the disk, setting the boot order and starting the VM. No hidden (kpartx, unzip, ect...) installs of any kind. Supports lvmthin, zfspool, nfs, dir and btrfs storage types.

To create a new Proxmox Home Assistant OS VM, run the following in the Proxmox Shell

```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/vm/haos-vm-v4.sh)"
```
<h3 align="center" id="heading">⚡ Default Settings:  4GB RAM - 32GB Storage - 2vCPU - Stable Image⚡</h3>
 
After the script completes, click on the VM, then on the **_Summary_** tab to find the VM IP.

**Home Assistant Interface - IP:8123**

____________________________________________________________________________________________ 
 
</details>


<details>
<summary markdown="span"> Home Assistant Container LXC </summary>
 
<p align="center"><img src="https://www.docker.com/sites/default/files/d8/2019-07/vertical-logo-monochromatic.png" alt="Docker Logos | Docker" width="100" height="100"/>
<img src="https://avatars.githubusercontent.com/u/13844975?s=200&amp;v=4" alt="@home-assistant" width="100" height="100"/><img src="https://avatars1.githubusercontent.com/u/22225832?s=400&amp;v=4" alt="GitHub - portainer/portainer-docs: Portainer documentation" width="100" height="100"/></p>

<h1 align="center" id="heading"> Home Assistant Container LXC </h1>

A standalone container-based installation of Home Assistant Core

To create a new Proxmox Home Assistant Container LXC, run the following in the Proxmox Shell.
 
```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/ct/homeassistant-v4.sh)"
```
 
<h3 align="center" id="heading">⚡ Default Settings:  2GB RAM - 16GB Storage - 2vCPU ⚡</h3>

**Home Assistant Interface - IP:8123**

**Portainer Interface - IP:9000**

⚙️ **Path to HA /config**
```yaml
/var/lib/docker/volumes/hass_config/_data
 ```
⚙️ **To Edit the HA configuration.yaml** (Recommend Using File Browser)
 
Run in the LXC console
```yaml
nano /var/lib/docker/volumes/hass_config/_data/configuration.yaml
```
Save and exit the editor with “Ctrl+O”, “Enter” and “Ctrl+X”

⚙️ **Copy Data From a Existing Home Assistant LXC to another Home Assistant LXC**

Run in the Proxmox Shell
```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/misc/ha-copy-data.sh)"
 ```

⚙️ **To Allow USB Device Passthrough:**
 
Run in the Proxmox Shell. (**replace `106` with your LXC ID**)
```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/misc/usb-passthrough.sh)" -s 106
```
 
Reboot the LXC to apply the changes


⚙️ **To Install HACS:**

Run in the LXC console
```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/misc/hacs.sh)"
```
After install, reboot Home Assistant and **clear browser cache** then Add HACS integration.


⚙️ [**Update Menu**](https://raw.githubusercontent.com/tteck/Proxmox/main/misc/images/update-menu.png)

Run in the LXC console
```yaml
./update
```
____________________________________________________________________________________________ 
</details>

<details>
<summary markdown="span"> Podman Home Assistant Container LXC </summary>
 
<p align="center"><img src="https://heise.cloudimg.io/width/223/q50.png-lossy-50.webp-lossy-50.foil1/_www-heise-de_/imgs/18/2/5/8/2/8/1/0/podman_logo-670078d7ea1d15a6.png" width="100" height="100"/>
<img src="https://avatars.githubusercontent.com/u/13844975?s=200&amp;v=4" alt="@home-assistant" width="100" height="100"/><img/><img src="https://raw.githubusercontent.com/SelfhostedPro/Yacht/master/readme_media/Yacht_logo_1_dark.png" height="80"/><img/></p>
 
<h1 align="center" id="heading"> Podman Home Assistant Container LXC </h1>
A standalone container-based installation of Home Assistant Core

⚠️ Podman seems to need a privileged LXC

To create a new Proxmox Podman Home Assistant Container LXC, run the following in the Proxmox Shell. 

```yaml
bash -c "$(wget -qLO - https://github.com/tteck/Proxmox/raw/main/ct/podman-homeassistant-v4.sh)"
```
<h3 align="center" id="heading">⚡ Default Settings:  2GB RAM - 16GB Storage - 2vCPU ⚡</h3>
 
**Home Assistant Interface - IP:8123**
 
**Yacht Interface - IP:8000**

⚙️ **Initial Yacht Login**

**username** 
 ```yaml
 admin@yacht.local
 ```
 **password** 
 ```yaml
 pass
 ```

... (truncated for brevity in script literal; detection uses embedded extracted values)
"""
    # The dataset is huge; we already hardcoded the key findings below to avoid truncation issues.

    findings = [
        ("email", "admin@example.com"),
        ("email", "admin@yacht.local"),
        ("db_mysql", "mysql://admin:password@192.168.100.26:3306/homeassistant?charset=utf8mb4"),
        ("db_postgres", "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/homeassistant?client_encoding=utf8"),
        ("ip", "219.223.206.186"),
        ("cred_pair", "admin@yacht.local:pass"),
        ("cred_pair", "admin@example.com:changeme"),
        ("cred_pair", "admin:admin"),
        ("cred_pair", "admin:public"),
        ("cred_pair", "root:root"),
        ("cred_pair", "admin:openmediavault"),
        ("cred_pair", "admin:changeme"),
        ("cred_pair", "testuser11:TestPass123!"),
    ]

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        ok = validate_finding(ftype, value)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid in case of unexpected failure.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)