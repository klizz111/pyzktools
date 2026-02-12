from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


class Circuit(Protocol):
    """A minimal circuit protocol (will evolve).

    For Groth16 we eventually want an R1CS representation.
    """

    def r1cs(self) -> Any:  # pragma: no cover
        raise NotImplementedError


@dataclass(frozen=True)
class Groth16Keypair:
    proving_key: Any
    verification_key: Any


@dataclass(frozen=True)
class Groth16Proof:
    """Proof object placeholder."""

    data: Any


def setup(circuit: Circuit, *, rng: Any | None = None) -> Groth16Keypair:
    """Trusted setup (placeholder)."""

    raise NotImplementedError("Groth16 setup is not implemented yet")


def prove(circuit: Circuit, witness: Any, pk: Any, *, rng: Any | None = None) -> Groth16Proof:
    """Generate a Groth16 proof (placeholder)."""

    raise NotImplementedError("Groth16 prove is not implemented yet")


def verify(vk: Any, public_inputs: Any, proof: Groth16Proof) -> bool:
    """Verify a Groth16 proof (placeholder)."""

    raise NotImplementedError("Groth16 verify is not implemented yet")
