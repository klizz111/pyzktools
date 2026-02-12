"""Cryptographic backends.

We start with a mock backend to validate API/contracts.
Real backends (e.g., BLS12-381 pairing) can be plugged in later.
"""

from __future__ import annotations

__all__ = ["mock", "pyecc_bls12_381"]
