from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


class Circuit(Protocol):
    """A minimal circuit protocol (will evolve)."""

    def constraints(self) -> Any:  # pragma: no cover
        raise NotImplementedError


@dataclass(frozen=True)
class PlonkKeypair:
    proving_key: Any
    verification_key: Any


@dataclass(frozen=True)
class PlonkProof:
    data: Any


def setup(circuit: Circuit, *, srs: Any | None = None, rng: Any | None = None) -> PlonkKeypair:
    raise NotImplementedError("PLONK setup is not implemented yet")


def prove(circuit: Circuit, witness: Any, pk: Any, *, rng: Any | None = None) -> PlonkProof:
    raise NotImplementedError("PLONK prove is not implemented yet")


def verify(vk: Any, public_inputs: Any, proof: PlonkProof) -> bool:
    raise NotImplementedError("PLONK verify is not implemented yet")
