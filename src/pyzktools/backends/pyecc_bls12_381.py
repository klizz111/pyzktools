from __future__ import annotations

"""BLS12-381 pairing backend powered by py_ecc.

This module intentionally exposes a small surface area to avoid coupling the
rest of the codebase to py_ecc internals.

Security note: py_ecc is a reference-ish implementation; it's great for
correctness and test vectors, not for high-performance production proving.
"""

from dataclasses import dataclass
from typing import Iterable, Sequence

try:
    from py_ecc.bls12_381 import (
        G1,
        G2,
        add,
        curve_order,
        multiply,
        neg,
        pairing,
        final_exponentiate,
        is_on_curve,
        b,
        b2,
    )
except Exception as e:  # pragma: no cover
    raise ImportError(
        "py_ecc is required for this backend. Install with: pyzktools[pyecc]"
    ) from e


Scalar = int
G1Point = tuple
G2Point = tuple
GTPoint = object


def _mod_fr(x: int) -> int:
    return x % curve_order


@dataclass(frozen=True)
class PyEccBLS12381Backend:
    """A minimal backend wrapper."""

    # NOTE:
    # py_ecc exports:
    #   - G1 / G2: generator points
    #   - Z1 / Z2: point at infinity (neutral element)
    # Our older API used g1_inf/g2_inf ambiguously; for backwards-compat we keep
    # it returning the generator, and add explicit g1_zero/g2_zero.

    def g1_gen(self) -> G1Point:
        return G1

    def g2_gen(self) -> G2Point:
        return G2

    def g1_zero(self) -> G1Point:
        from py_ecc.bls12_381 import Z1

        return Z1

    def g2_zero(self) -> G2Point:
        from py_ecc.bls12_381 import Z2

        return Z2

    def g1_inf(self) -> G1Point:
        # Back-compat alias for generator.
        return self.g1_gen()

    def g2_inf(self) -> G2Point:
        # Back-compat alias for generator.
        return self.g2_gen()

    def g1_add(self, p: G1Point, q: G1Point) -> G1Point:
        return add(p, q)

    def g2_add(self, p: G2Point, q: G2Point) -> G2Point:
        return add(p, q)

    def g1_mul(self, p: G1Point, s: Scalar) -> G1Point:
        return multiply(p, _mod_fr(s))

    def g2_mul(self, p: G2Point, s: Scalar) -> G2Point:
        return multiply(p, _mod_fr(s))

    def g1_neg(self, p: G1Point) -> G1Point:
        return neg(p)

    def g2_neg(self, p: G2Point) -> G2Point:
        return neg(p)

    def pairing(self, p: G1Point, q: G2Point) -> GTPoint:
        # py_ecc pairing returns an FQ12 element; we final exponentiate for a stable GT element
        return final_exponentiate(pairing(q, p))

    def msm_g1(self, bases: Sequence[G1Point], scalars: Sequence[Scalar]) -> G1Point:
        if len(bases) != len(scalars):
            raise ValueError("msm length mismatch")
        acc = self.g1_zero()
        for b0, s0 in zip(bases, scalars, strict=True):
            acc = self.g1_add(acc, self.g1_mul(b0, int(s0)))
        return acc

    def msm_g2(self, bases: Sequence[G2Point], scalars: Sequence[Scalar]) -> G2Point:
        if len(bases) != len(scalars):
            raise ValueError("msm length mismatch")
        acc = self.g2_zero()
        for b0, s0 in zip(bases, scalars, strict=True):
            acc = self.g2_add(acc, self.g2_mul(b0, int(s0)))
        return acc

    def validate_points(self, g1_points: Iterable[G1Point] = (), g2_points: Iterable[G2Point] = ()) -> None:
        for p in g1_points:
            if not is_on_curve(p, b):
                raise ValueError("G1 point not on curve")
        for q in g2_points:
            if not is_on_curve(q, b2):
                raise ValueError("G2 point not on curve")
