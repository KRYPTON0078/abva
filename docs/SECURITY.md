# Security & industrial hardening

ABVA is an **educational** analyzer. Hardening focuses on safe operation:

## Path sandbox

Only `challenges/`, `out/`, and `models/` under the repo root are writable/readable
for analysis targets. Arbitrary host paths are rejected (`SandboxError`).

## Audit trail

JSONL events under `out/audit/abva_audit.jsonl` (`analyze_start` / `analyze_done`).

## Resource limits

Timeouts, stdin size, corpus mutations, and batch workers are clamped
(`abva/security/limits.py`).

## Integrity

```bash
abva manifest
abva verify-manifest
```

## Schema checks

Findings / analysis dicts validated before report write.

## Doctor

```bash
abva doctor
```

## Non-goals

Still no ROP/shellcode/weaponized exploit generation.
