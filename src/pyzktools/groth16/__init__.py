"""Groth16 proving system (placeholder).

Goal: provide pure-Python implementations.
Public API will stabilize after field/curve/pairing layers land.
"""

from __future__ import annotations

from .api import Groth16Keypair, Groth16Proof, setup, prove, verify

__all__ = [
    "Groth16Keypair",
    "Groth16Proof",
    "setup",
    "prove",
    "verify",
]
