# Based on the stable Ubuntu 22.04 base image
FROM ubuntu:22.04

# Disable interactive prompts
ENV DEBIAN_FRONTEND=noninteractive

# Install core dependencies
# locales and iputils-ping are recommended for dev environments to prevent encoding issues and aid network debugging
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    openssh-server git python3 python3-pip python-is-python3 \
    bash locales vim procps tar curl wget iputils-ping \
    # Common system client tools for credential verification (databases)
    mysql-client postgresql-client redis-tools \
    # Build dependencies required by some Python packages (e.g. cryptography, psycopg2)
    build-essential libssl-dev libffi-dev libpq-dev \
    nmap \
    && update-ca-certificates \
    && locale-gen en_US.UTF-8 \
    && pip install --no-cache-dir --upgrade pip certifi
    # && rm -rf /var/lib/apt/lists/*

# Set locale (optional; prevents garbled terminal output)
ENV LANG=en_US.UTF-8

# SSH configuration
RUN mkdir -p /var/run/sshd \
    && sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config \
    && sed -i 's/#UseDNS yes/UseDNS no/' /etc/ssh/sshd_config \
    # Set root password
    && echo 'root:123' | chpasswd

# Python environment setup and full dependency installation
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple \
    && python3 -m pip install --upgrade pip
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt



# Working directory
RUN mkdir -p /home/workspace
WORKDIR /home/workspace

# Copy custom executor
COPY executor.py .
RUN chmod +x executor.py

EXPOSE 22

# --- Core settings ---
# -D: run sshd in the foreground (required)
# -e: log to stderr (makes logs visible via docker logs)
CMD ["/usr/sbin/sshd", "-D", "-e"]
