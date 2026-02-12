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
        b_query_g1=[],
        b_query_g2=[],
        l_query_g1=[],
        h_query_g1=be.g1(0),
        ic_g1=[be.g1(0)],
    )

    proof = Groth16Proof(a=be.g1(1), b=be.g2(1), c=be.g1(1))

    with pytest.raises(ValueError):
        verify_qap(be, crs, proof, public_inputs=[be.f(1)])


def test_prove_rejects_private_variable_length_mismatch():
    from pyzktools.groth16.qap import QAPEvaluations
    from pyzktools.groth16.qap_prover import Groth16QAPInstance, prove_qap

    Fp = MockField(101)
    be = MockPairingBackend(Fp)

    qap = QAPEvaluations(a=[be.f(0), be.f(0)], b=[be.f(0), be.f(0)], c=[be.f(0), be.f(0)])
    inst = Groth16QAPInstance(qap=qap, h_scalar=be.f(0), n_public=0)

    crs = Groth16CRS(
        alpha_g1=be.g1(1),
        beta_g2=be.g2(1),
        beta_g1=be.g1(1),
        gamma_g2=be.g2(1),
        delta_g2=be.g2(1),
        delta_g1=be.g1(1),
        a_query_g1=[be.g1(0), be.g1(0)],
        b_query_g1=[be.g1(0), be.g1(0)],
        b_query_g2=[be.g2(0), be.g2(0)],
        # Expecting private vars = witness[1:] length=1, but provide 0 queries => mismatch
        l_query_g1=[],
        h_query_g1=be.g1(0),
        ic_g1=[be.g1(0)],
    )

    with pytest.raises(ValueError):
        prove_qap(be, crs, inst, witness=[be.f(1), be.f(2)], public_inputs=[], r=be.f(0), s=be.f(0))
