from __future__ import annotations

"""Pairing-backend demo generator (no real arithmeticization).

Goal
----
Provide a *statement-bound* set of (CRS, instance, witness, public_inputs)
that exercises `prove_qap` / `verify_qap` on a *real pairing backend*.

This is intentionally minimal and NOT a full Groth16 setup.

Statement
---------
We bind a single public input x and require:

    x == k

for a fixed constant k chosen by the demo.

How it works
------------
We choose CRS such that the Groth16 verification equation reduces to:

    e(alpha, beta) == e(alpha, beta) * e(vk_x, gamma)

So it holds iff vk_x is the identity in G1.

We set:
- proof.A = alpha, proof.B = beta, proof.C = 0 by making all queries 0 and r=s=0
- IC so that vk_x = IC[0] + x*IC[1] = (k-x) * G1
  (i.e. IC[0] = k*G1, IC[1] = -G1)
Then vk_x is identity iff x == k.

This gives us a clean positive/negative test for public input binding on real pairings.
"""

from dataclasses import dataclass

from pyzktools.groth16.qap import Groth16CRS, QAPEvaluations
from pyzktools.groth16.qap_prover import Groth16QAPInstance


@dataclass(frozen=True)
class PairingIdentityDemoInputs:
    crs: Groth16CRS[int, tuple, tuple]
    inst: Groth16QAPInstance[int]
    witness: list[int]
    public_inputs: list[int]


def make_pairing_identity_demo_inputs(
    be: object,
    *,
    k: int,
) -> PairingIdentityDemoInputs:
    """Create demo inputs for a pairing backend.

    Expected backend methods (duck-typed):
      - g1_inf(), g2_inf(), g1_mul(p,s), g2_mul(p,s), g1_neg(p)
      - pairing(p,q), msm_g1(bases, scalars), msm_g2(...)

    We keep witness length 2: [1, x].
    """

    # One public input x.
    n_public = 1

    # Witness layout: [1, x]
    x = k
    witness = [1, x]
    public_inputs = [x]

    # QAP evals are unused but must match witness length.
    qap = QAPEvaluations(a=[0, 0], b=[0, 0], c=[0, 0])
    inst = Groth16QAPInstance(qap=qap, h_scalar=0, n_public=n_public)

    # Resolve generator vs zero in a duck-typed way.
    g1_gen = getattr(be, "g1_gen", be.g1_inf)
    g2_gen = getattr(be, "g2_gen", be.g2_inf)
    g1_zero = getattr(be, "g1_zero", lambda: be.g1_mul(g1_gen(), 0))
    g2_zero = getattr(be, "g2_zero", lambda: be.g2_mul(g2_gen(), 0))

    # CRS pieces
    alpha_g1 = g1_zero()
    beta_g2 = g2_zero()
    beta_g1 = g1_zero()

    gamma_g2 = g2_gen()
    delta_g2 = g2_gen()
    delta_g1 = g1_gen()

    # All prover queries 0 so A,B,C become alpha/beta/0 (when r=s=0)
    a_query_g1 = [be.g1_mul(delta_g1, 0), be.g1_mul(delta_g1, 0)]
    b_query_g1 = [be.g1_mul(delta_g1, 0), be.g1_mul(delta_g1, 0)]
    b_query_g2 = [be.g2_mul(delta_g2, 0), be.g2_mul(delta_g2, 0)]

    # No private vars => empty L query.
    l_query_g1: list[tuple] = []

    # h query unused.
    h_query_g1 = be.g1_mul(delta_g1, 0)

    # IC binds x to k: vk_x = k*G1 + x*(-G1)
    g1 = g1_gen()
    ic0 = be.g1_mul(g1, k)
    ic1 = be.g1_neg(g1)

    crs = Groth16CRS(
        alpha_g1=alpha_g1,
        beta_g2=beta_g2,
        beta_g1=beta_g1,
        gamma_g2=gamma_g2,
        delta_g2=delta_g2,
        delta_g1=delta_g1,
        a_query_g1=a_query_g1,
        b_query_g1=b_query_g1,
        b_query_g2=b_query_g2,
        l_query_g1=l_query_g1,
        h_query_g1=h_query_g1,
        ic_g1=[ic0, ic1],
    )

    return PairingIdentityDemoInputs(crs=crs, inst=inst, witness=witness, public_inputs=public_inputs)
