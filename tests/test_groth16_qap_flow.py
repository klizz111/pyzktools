from __future__ import annotations

from pyzktools.backends.mock import MockField, MockPairingBackend
from pyzktools.groth16.qap import Groth16CRS, QAPEvaluations
from pyzktools.groth16.qap_prover import Groth16QAPInstance, prove_qap, verify_qap


def test_groth16_qap_happy_path_mock():
    # Prime field for exponents
    Fp = MockField(101)
    be = MockPairingBackend(Fp)

    # We'll craft values that satisfy the verify equation:
    #   e(A,B) = e(alpha,beta) * e(vk_x,gamma) * e(C,delta)
    # In mock backend, exponents add/multiply, so choosing gamma=delta=1 and vk_x=0
    # reduces to: A*B = alpha*beta + C.

    qap = QAPEvaluations(
        a=[be.f(0), be.f(0), be.f(0)],
        b=[be.f(0), be.f(0), be.f(0)],
        c=[be.f(0), be.f(0), be.f(0)],
    )

    # Witness assignments a_i
    w = [be.f(2), be.f(4), be.f(6)]

    alpha = be.f(3)
    beta = be.f(5)
    crs = Groth16CRS(
        alpha_g1=be.g1(int(alpha.v)),
        beta_g2=be.g2(int(beta.v)),
        beta_g1=be.g1(int(beta.v)),
        gamma_g2=be.g2(1),
        delta_g2=be.g2(1),
        delta_g1=be.g1(1),
        a_query_g1=[be.g1(0), be.g1(0), be.g1(0)],
        b_query_g1=[be.g1(0), be.g1(0), be.g1(0)],
        b_query_g2=[be.g2(0), be.g2(0), be.g2(0)],
        l_query_g1=[be.g1(0)],
        h_query_g1=be.g1(0),
        ic_g1=[be.g1(0), be.g1(0)],
    )

    inst = Groth16QAPInstance(qap=qap, h_scalar=be.f(0), n_public=1)

    public_inputs = [be.f(0)]
    proof = prove_qap(be, crs, inst, witness=w, public_inputs=public_inputs, r=be.f(0), s=be.f(0))

    assert verify_qap(be, crs, proof, public_inputs=public_inputs) is True


def test_groth16_qap_rejects_bad_public_input_length():
    Fp = MockField(101)
    be = MockPairingBackend(Fp)

    qap = QAPEvaluations(a=[be.f(1)], b=[be.f(1)], c=[be.f(1)])
    crs = Groth16CRS(
        alpha_g1=be.g1(1),
        beta_g2=be.g2(1),
        beta_g1=be.g1(1),
        gamma_g2=be.g2(1),
        delta_g2=be.g2(1),
        delta_g1=be.g1(1),
        a_query_g1=[be.g1(1)],
        b_query_g1=[be.g1(1)],
        b_query_g2=[be.g2(1)],
        l_query_g1=[],
        h_query_g1=be.g1(0),
        ic_g1=[be.g1(0)],
    )

    inst = Groth16QAPInstance(qap=qap, h_scalar=be.f(0), n_public=0)
    proof = prove_qap(be, crs, inst, witness=[be.f(1)], public_inputs=[], r=be.f(0), s=be.f(0))

    try:
        verify_qap(be, crs, proof, public_inputs=[be.f(1)])
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
