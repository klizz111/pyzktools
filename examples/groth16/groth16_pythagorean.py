from __future__ import annotations

"""Demo: prove that a^2 + b^2 = c^2 with Groth16 (toy, QAP-eval-only).

- Public input: c
- Private witness: a, b

This demo uses the mock backend, so it is NOT secure. It's intended to show
how you would wire a statement/witness into our current `prove_qap` contract.

Run:
    python examples/groth16_pythagorean.py
"""

from pyzktools.backends.mock import MockField, MockPairingBackend
from pyzktools.groth16.demo_pythagorean import make_pythagorean_demo_inputs
from pyzktools.groth16.qap_prover import prove_qap, verify_qap


def main() -> None:
    Fp = MockField(101)
    be = MockPairingBackend(Fp)

    # Classic 3-4-5 triangle
    a, b, c = 3, 4, 5

    demo = make_pythagorean_demo_inputs(be, a=a, b=b, c=c)

    proof = prove_qap(
        be,
        demo.crs,
        demo.inst,
        witness=demo.witness,
        public_inputs=demo.public_inputs,
        r=be.f(0),
        s=be.f(0),
    )

    ok = verify_qap(be, demo.crs, proof, public_inputs=demo.public_inputs)
    print(f"statement: a^2 + b^2 = c^2  with c public; c={c}")
    print(f"witness: a={a}, b={b} (private)")
    print("verify:", ok)

    # Negative test: verify the same proof against a *different statement* (wrong c).
    wrong_c = c + 1
    bad_ok = verify_qap(be, demo.crs, proof, public_inputs=[be.f(wrong_c)])
    print("verify against wrong public input c=", wrong_c, ":", bad_ok)


if __name__ == "__main__":
    main()
