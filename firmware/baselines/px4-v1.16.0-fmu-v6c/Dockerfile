FROM ubuntu:24.04

LABEL org.opencontainers.image.title="DCU CP-11 PX4 v1.16.0 baseline build"
LABEL org.opencontainers.image.description="Ubuntu 24.04 ARM toolchain for unmodified PX4 FMUv6C; no simulator tools"
LABEL jp.dcu.px4.commit="6ea3539157ca358c70a515878b77077af7d4611d"

COPY ubuntu.sh requirements.txt /tmp/px4-setup/

RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
       ca-certificates gnupg gosu lsb-release software-properties-common sudo wget \
    && bash /tmp/px4-setup/ubuntu.sh --no-sim-tools \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* /tmp/px4-setup

WORKDIR /src
CMD ["bash"]
