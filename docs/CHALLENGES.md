# Challenge suite

ABVA ships **fifteen** intentional Linux ELF educational binaries (C1–C15).

See [`challenges/README.md`](../challenges/README.md) and [`docs/ADVANCED.md`](ADVANCED.md).

## RL-oriented

- C2 menu, C5 guarded, C9 multistage, C15 deep FSM

## Protocol-oriented

- C10 length-prefix, C13 nested framing

## Memory-management toys

- C6 heap overflow, C11 UAF, C12 double-free

## Contrast

- C14 built with `-fstack-protector-all` to show canary abort behavior
