from __future__ import annotations

from pyzktools.backends.mock import MockField, MockPairingBackend
from pyzktools.groth16.demo_pythagorean import make_pythagorean_demo_inputs
from pyzktools.groth16.qap_prover import prove_qap, verify_qap


def test_pythagorean_demo_passes_for_345():
    Fp = MockField(101)
    be = MockPairingBackend(Fp)

    demo = make_pythagorean_demo_inputs(be, a=3, b=4, c=5)

    proof = prove_qap(
        be,
        demo.crs,
        demo.inst,
        witness=demo.witness,
        public_inputs=demo.public_inputs,
        r=be.f(0),
        s=be.f(0),
    )

    assert verify_qap(be, demo.crs, proof, public_inputs=demo.public_inputs) is True


def test_pythagorean_demo_fails_for_wrong_c():
    Fp = MockField(101)
    be = MockPairingBackend(Fp)

    demo = make_pythagorean_demo_inputs(be, a=3, b=4, c=5)

    proof = prove_qap(
        be,
        demo.crs,
        demo.inst,
        witness=demo.witness,
        public_inputs=demo.public_inputs,
        r=be.f(0),
        s=be.f(0),
    )

    assert verify_qap(be, demo.crs, proof, public_inputs=[be.f(6)]) is False
