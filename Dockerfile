# syntax=docker/dockerfile:1
# Educational ABVA sandbox image (Linux ELF + angr). Portable via Docker/Podman.

FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    ABVA_CONTAINER=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.11 \
    python3.11-venv \
    python3-pip \
    build-essential \
    gcc \
    make \
    gdb \
    git \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml README.md abva.toml ./
COPY abva ./abva
COPY challenges ./challenges
COPY scripts ./scripts
COPY tests ./tests
COPY docs ./docs
COPY Makefile ./

RUN python3.11 -m pip install --upgrade pip setuptools wheel \
    && python3.11 -m pip install -e ".[dev]" \
    && make -C challenges all

RUN useradd -m -u 1000 abva \
    && mkdir -p /app/out /app/models \
    && chown -R abva:abva /app

USER abva

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=2 \
  CMD abva version || exit 1

ENTRYPOINT ["abva"]
CMD ["--help"]
