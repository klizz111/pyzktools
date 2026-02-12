from __future__ import annotations

"""Groth16 (QAP-eval-only) end-to-end example using the mock backend.

This example is NOT cryptographically secure. It's meant to demonstrate the
contract (data shapes) for:

- QAPEvaluations (evaluated at tau)
- Groth16CRS (external CRS)
- Groth16QAPInstance (includes h_scalar and n_public)
- prove_qap / verify_qap

Run:
    python examples/groth16_qap_mock.py
"""

from pyzktools.backends.mock import MockField, MockPairingBackend
from pyzktools.groth16.qap import Groth16CRS, QAPEvaluations
from pyzktools.groth16.qap_prover import Groth16QAPInstance, prove_qap, verify_qap


def main() -> None:
    # Exponent field for the mock groups
    Fp = MockField(101)
    be = MockPairingBackend(Fp)

    # Witness layout expected by Groth16QAPInstance:
    #   witness = [a_0 (=1), public_1..public_n, private_1..private_m]
    n_public = 1
    # We'll set public_1 = 0 for the happy-path so verification can succeed even
    # when IC binds the public input.
    witness = [be.f(1), be.f(0), be.f(9)]
    public_inputs = [witness[1]]

    # QAP evaluations at tau (A_i(tau), B_i(tau), C_i(tau))
    # Here we keep them all 0 to make the example algebraically simple.
    qap = QAPEvaluations(
        a=[be.f(0), be.f(0), be.f(0)],
        b=[be.f(0), be.f(0), be.f(0)],
        c=[be.f(0), be.f(0), be.f(0)],
    )

    # h_scalar is defined by the arithmeticization pipeline as:
    #   A(tau)*B(tau) - C(tau) = h_scalar * Z(tau)
    # Under this eval-only contract, Z(tau) is assumed absorbed into CRS.H query.
    # Since A,B,C are 0 in this toy example, we set h_scalar = 0.
    inst = Groth16QAPInstance(qap=qap, h_scalar=be.f(0), n_public=n_public)

    # CRS (external). For the mock backend we only need internal consistency so that
    # the verification equation holds.
    #
    # We choose gamma=delta=1 and bind public inputs via IC:
    #   vk_x = IC[0] + public_1 * IC[1]
    # We'll set IC[0]=0, IC[1]=1 so vk_x == public_1.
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
        l_query_g1=[be.g1(0)],  # one private variable -> one L query
        h_query_g1=be.g1(0),
        ic_g1=[be.g1(0), be.g1(1)],
    )

    proof = prove_qap(
        be,
        crs,
        inst,
        witness=witness,
        public_inputs=public_inputs,
        r=be.f(0),
        s=be.f(0),
    )

    ok = verify_qap(be, crs, proof, public_inputs=public_inputs)

    print("Proof:")
    print("  A:", proof.a)
    print("  B:", proof.b)
    print("  C:", proof.c)
    print("verify:", ok)

    # Negative test: same proof, but verifier is given a different public input.
    wrong_ok = verify_qap(be, crs, proof, public_inputs=[be.f(1)])
    print("verify with wrong public input (1):", wrong_ok)

    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
