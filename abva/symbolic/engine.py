"""angr-based symbolic exploration for crash / hijack candidates.

Educational scope only: finds crashing inputs and classifies likely sink
types. Does NOT generate ROP chains, shellcode, or weaponized exploits.
"""

from __future__ import annotations
