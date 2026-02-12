from __future__ import annotations

import pytest


# py_ecc's BLS12-381 field arithmetic can trigger deep recursion on Windows,
# leading to a hard stack overflow (process abort). We still keep these tests
# for Linux/macOS and CI.
import sys

if sys.platform.startswith("win"):
    pytest.skip("skip py_ecc BLS12-381 backend tests on Windows (stack overflow)", allow_module_level=True)


pytest.importorskip("py_ecc.bls12_381")

from py_ecc.bls12_381 import G1, G2, add, curve_order, multiply  # noqa: E402

from pyzktools.backends.pyecc_bls12_381 import PyEccBLS12381Backend  # noqa: E402


def test_pairing_bilinearity_basic():
    be = PyEccBLS12381Backend()

    a = 123
    b = 456

    P = multiply(G1, a % curve_order)
    Q = multiply(G2, b % curve_order)

    # Avoid GT exponentiation (**), which can recurse and stack-overflow on Windows.
    # Instead use equivalent bilinear identities:
    #   e(aP, Q) == e(P, aQ)
    #   e(aP, bQ) == e(P, (ab)Q)

    left1 = be.pairing(multiply(G1, a % curve_order), G2)
    right1 = be.pairing(G1, multiply(G2, a % curve_order))
    assert left1 == right1

    left2 = be.pairing(P, Q)
    right2 = be.pairing(G1, multiply(G2, (a * b) % curve_order))
    assert left2 == right2


def test_msm_g1_matches_naive():
    be = PyEccBLS12381Backend()

    bases = [G1, add(G1, G1)]
    scalars = [3, 5]

    got = be.msm_g1(bases, scalars)

    naive = add(multiply(G1, 3), multiply(add(G1, G1), 5))
    assert got == naive
