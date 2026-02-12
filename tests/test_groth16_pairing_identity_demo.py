from __future__ import annotations

import pytest

pytest.importorskip("py_ecc.bls12_381")

from pyzktools.backends.pyecc_bls12_381 import PyEccBLS12381Backend
from pyzktools.groth16.demo_pairing_identity import make_pairing_identity_demo_inputs
from pyzktools.groth16.qap_prover import prove_qap, verify_qap


def test_pairing_demo_public_input_binding():
    be = PyEccBLS12381Backend()

    demo = make_pairing_identity_demo_inputs(be, k=42)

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
    assert verify_qap(be, demo.crs, proof, public_inputs=[43]) is False
