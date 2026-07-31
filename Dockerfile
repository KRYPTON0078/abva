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
