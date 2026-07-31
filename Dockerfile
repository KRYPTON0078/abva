# syntax=docker/dockerfile:1
# Educational ABVA sandbox image (Linux ELF + angr). Portable via Docker/Podman.

FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
