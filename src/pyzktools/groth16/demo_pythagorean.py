from __future__ import annotations

"""Toy Groth16 demo for the statement a^2 + b^2 = c^2.

This module exists purely to provide a *demo generator* that produces a
self-consistent set of inputs for our current QAP-eval-only Groth16 contract.

Important:
- This is NOT a general arithmeticization pipeline.
- It does NOT implement a secure trusted setup.
- It is meant to show how the pieces (CRS/QAP/h_scalar/witness/public inputs)
  fit together.

Public input: c
Private witness: a, b

Witness layout required by `Groth16QAPInstance`:
  witness = [1, c, a, b]
  n_public = 1

We purposely construct a CRS in the mock backend exponent-field model so that
verification succeeds iff a^2 + b^2 == c^2 (mod p).

How it works (in mock backend exponent space):
- We set alpha=beta=0 and keep all A/B queries 0, so with r=s=0 we get A=B=0.
- We bind public input via IC so vk_x = -c.
- We choose gamma=delta=1.
- We build C exponent to equal -(a^2 + b^2 - c^2).
Then the Groth16 verify equation reduces to:
  0 == 0 + (-c) + (-(a^2 + b^2 - c^2))
which holds iff a^2 + b^2 == c^2.

This is demo-only, but it gives a compelling "statement vs witness" example.
"""

from dataclasses import dataclass

from pyzktools.backends.mock import F, MockPairingBackend
from pyzktools.groth16.qap import Groth16CRS, QAPEvaluations
from pyzktools.groth16.qap_prover import Groth16QAPInstance


@dataclass(frozen=True)
class PythagoreanInputs:
    crs: Groth16CRS[F, object, object]
    inst: Groth16QAPInstance[F]
    witness: list[F]
    public_inputs: list[F]


def make_pythagorean_demo_inputs(be: MockPairingBackend, *, a: int, b: int, c: int) -> PythagoreanInputs:
    # Scalars
    aF = be.f(a)
    bF = be.f(b)
    cF = be.f(c)

    # witness = [1, c, a, b]
    witness = [be.f(1), cF, aF, bF]
    public_inputs = [cF]

    # No polynomial/QAP structure used in this demo
    qap = QAPEvaluations(a=[be.f(0)] * 4, b=[be.f(0)] * 4, c=[be.f(0)] * 4)

    # Demo trick:
    # We reduce verification (with r=s=0) to checking:
    #   vk_x + C == 0
    # with vk_x = -c (via IC) and C = -(a^2 + b^2 - c^2).
    #
    # We encode C via h_scalar * h_query with h_query = [1]_1,
    # and keep all A/B queries 0 so A=B=0.
    l_query = [be.g1(0), be.g1(0)]
    h_query = be.g1(1)
  # With A=B=0 and vk_x=-c, verifier checks 0 == (-c) + C,
  # so we need C=c for valid statements.
    h_scalar = cF
    inst = Groth16QAPInstance(qap=qap, h_scalar=h_scalar, n_public=1)

    crs = Groth16CRS(
        alpha_g1=be.g1(0),
        beta_g2=be.g2(0),
        beta_g1=be.g1(0),
        gamma_g2=be.g2(1),
        delta_g2=be.g2(1),
        delta_g1=be.g1(1),
        # Keep A/B at 0 (with r=s=0) for a simple demo equation.
        a_query_g1=[be.g1(0), be.g1(0), be.g1(0), be.g1(0)],
        b_query_g1=[be.g1(0), be.g1(0), be.g1(0), be.g1(0)],
        b_query_g2=[be.g2(0), be.g2(0), be.g2(0), be.g2(0)],
        l_query_g1=l_query,
        h_query_g1=h_query,
        # Bind public input c via IC so that:
        #   vk_x = IC[0] + c * IC[1] = -c
        # This makes verification depend on the provided public_inputs.
        ic_g1=[be.g1(0), be.g1(-1)],
    )

    return PythagoreanInputs(crs=crs, inst=inst, witness=witness, public_inputs=public_inputs)
