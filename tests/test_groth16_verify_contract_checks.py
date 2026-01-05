from __future__ import annotations

import pytest

from pyzktools.backends.mock import MockField, MockPairingBackend
from pyzktools.groth16.qap import Groth16CRS
from pyzktools.groth16.qap_prover import verify_qap
from pyzktools.groth16.qap import Groth16Proof


def test_verify_rejects_ic_length_mismatch():
    Fp = MockField(101)
    be = MockPairingBackend(Fp)

    crs = Groth16CRS(
        alpha_g1=be.g1(1),
        beta_g2=be.g2(1),
        beta_g1=be.g1(1),
        gamma_g2=be.g2(1),
        delta_g2=be.g2(1),
        delta_g1=be.g1(1),
        a_query_g1=[],
        b_query_g2=[],
        c_query_g1=[],
        ic_g1=[be.g1(0)],
    )

    proof = Groth16Proof(a=be.g1(1), b=be.g2(1), c=be.g1(1))

    with pytest.raises(ValueError):
        verify_qap(be, crs, proof, public_inputs=[be.f(1)])
