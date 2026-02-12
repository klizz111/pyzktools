"""Groth16 proving system (placeholder).

Goal: provide pure-Python implementations.
Public API will stabilize after field/curve/pairing layers land.
"""

from __future__ import annotations

from .api import Groth16Keypair, Groth16Proof, setup, prove, verify
from .qap import Groth16CRS, Groth16Proof as Groth16TripletProof, QAPEvaluations
from .qap_prover import Groth16QAPInstance, prove_qap, verify_qap

__all__ = [
    "Groth16Keypair",
    "Groth16Proof",
    "Groth16CRS",
    "Groth16TripletProof",
    "QAPEvaluations",
    "Groth16QAPInstance",
    "prove_qap",
    "verify_qap",
    "setup",
    "prove",
    "verify",
]
