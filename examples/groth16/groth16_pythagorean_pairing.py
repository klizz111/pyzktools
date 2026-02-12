from __future__ import annotations

"""Pairing-backend pythagorean demo generator.

This is a minimal demo that constructs a CRS and instance such that
verification succeeds iff a^2 + b^2 == c^2 (mod curve_order) when the
verifier provides the expected public inputs.

Notes / trade-offs:
- This is a demo-only construction. The CRS is deliberately tailored to the
  particular witness values (it is not a secure, general-purpose setup).
- We require the verifier to provide two public inputs: c and c^2. That lets
  us bind the quadratic term into the verification equation using the pairing.
"""

from dataclasses import dataclass
from typing import Any

from pyzktools.groth16.qap import Groth16CRS, QAPEvaluations
from pyzktools.groth16.qap_prover import Groth16QAPInstance
from pyzktools.groth16.qap_prover import prove_qap, verify_qap

@dataclass(frozen=True)
class PythagoreanPairingInputs:
    crs: Groth16CRS[int, tuple, tuple]
    inst: Groth16QAPInstance[int]
    witness: list[int]
    public_inputs: list[int]


def make_pythagorean_pairing_demo_inputs(be: Any, *, a: int, b: int, c: int) -> PythagoreanPairingInputs:
    """Create demo inputs for a pairing backend.

    Public inputs (2): [c, c^2]

    Witness layout: [1, c, c^2, a, b]

    Construction idea:
    - Choose l_query_g1 so that the l_term computed during proving equals a^2 + b^2.
      We do this by putting group elements g1^{a} and g1^{b} as l_query bases;
      when MSM'd with priv=[a,b] the resulting exponent is a*a + b*b.
    - Leave h_term unused (h_scalar = 0).
    - Set IC so that vk_x = -c^2 * G1 (i.e. ic_g1 = [0, 0, -G1]).
    - Pick gamma = G2, delta = G2 (so verification requires vk_x + C == 0 in
      the exponent field), hence enforcing a^2 + b^2 == c^2.

    This is demo-only and intentionally depends on witness values when
    constructing the CRS.
    """

    # Public inputs count: c and c^2
    n_public = 2

    # Witness: [1, c, c^2, a, b]
    witness = [1, c, c * c, a, b]
    public_inputs = [c, c * c]

    # QAP evals are unused but must match witness length; keep zeros.
    qap = QAPEvaluations(a=[0] * len(witness), b=[0] * len(witness), c=[0] * len(witness))

    # h_scalar unused for this construction
    inst = Groth16QAPInstance(qap=qap, h_scalar=0, n_public=n_public)

    # Resolve generators / zeros in a backend-agnostic way
    g1_gen = getattr(be, "g1_gen", be.g1_inf)
    g2_gen = getattr(be, "g2_gen", be.g2_inf)
    g1_zero = getattr(be, "g1_zero", lambda: be.g1_mul(g1_gen(), 0))
    g2_zero = getattr(be, "g2_zero", lambda: be.g2_mul(g2_gen(), 0))

    # CRS axes
    alpha_g1 = g1_zero()
    beta_g2 = g2_zero()
    beta_g1 = g1_zero()

    # gamma: generator (we want vk_x to matter) and delta: generator
    gamma_g2 = g2_gen()
    delta_g2 = g2_gen()
    delta_g1 = g1_gen()

    # Keep A/B queries zero so A=B=alpha/beta when r=s=0
    a_query_g1 = [be.g1_mul(delta_g1, 0) for _ in range(len(witness))]
    b_query_g1 = [be.g1_mul(delta_g1, 0) for _ in range(len(witness))]
    b_query_g2 = [be.g2_mul(delta_g2, 0) for _ in range(len(witness))]

    # Private variables are a,b -> we need l_query_g1 length == 2
    # Put group bases whose exponents equal a and b so that msm(l_query, [a,b]) = a^2 + b^2
    l_query_g1 = [be.g1_mul(g1_gen(), a), be.g1_mul(g1_gen(), b)]

    # h query unused
    h_query_g1 = be.g1_mul(g1_gen(), 0)

    # IC binds public inputs [c, c^2] so we make:
    #   vk_x = ic0 + c*ic1 + c^2*ic2 = -c^2 * G1
    # thus ic0 = 0, ic1 = 0, ic2 = -G1
    g1 = g1_gen()
    ic0 = g1_zero()
    ic1 = g1_zero()
    ic2 = be.g1_neg(g1)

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
        ic_g1=[ic0, ic1, ic2],
    )

    return PythagoreanPairingInputs(crs=crs, inst=inst, witness=witness, public_inputs=public_inputs)


def test_pythagorean_pairing_demo_passes_for_345():
    # Skip if py_ecc is not installed (backend requires it).
    try:
        from pyzktools.backends.pyecc_bls12_381 import PyEccBLS12381Backend
    except Exception:  # pragma: no cover - best-effort skip
        raise "py_ecc is required for this test. Install with: pyzktools[pyecc]"
    
    be = PyEccBLS12381Backend()

    demo = make_pythagorean_pairing_demo_inputs(be, a=3, b=4, c=5)

    proof = prove_qap(
        be,
        demo.crs,
        demo.inst,
        witness=demo.witness,
        public_inputs=demo.public_inputs,
        r=0,
        s=0,
    )

    assert verify_qap(be, demo.crs, proof, public_inputs=demo.public_inputs) is True
    
if __name__ == "__main__":
    test_pythagorean_pairing_demo_passes_for_345()
    print("Test passed: 3^2 + 4^2 == 5^2 verified successfully with pairing-based demo.")