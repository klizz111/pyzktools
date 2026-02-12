from __future__ import annotations

"""Groth16 (QAP-eval-only) demo on a *real pairing* backend (BLS12-381 via py_ecc).

This is NOT a full Groth16 implementation (no R1CS/QAP arithmeticization, no trusted setup).
It only demonstrates that our `prove_qap` / `verify_qap` contract works correctly with a
pairing backend and that public inputs are actually bound via IC.

Run:
    python examples/groth16_pairing_identity.py

Requires:
    python -m pip install -e ".[pyecc]"
"""

from pyzktools.backends.pyecc_bls12_381 import PyEccBLS12381Backend
from pyzktools.groth16.demo_pairing_identity import make_pairing_identity_demo_inputs
from pyzktools.groth16.qap_prover import prove_qap, verify_qap


def main() -> None:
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

    ok = verify_qap(be, demo.crs, proof, public_inputs=demo.public_inputs)
    bad_ok = verify_qap(be, demo.crs, proof, public_inputs=[43])

    print("Groth16 pairing demo (public input binding)")
    print("  statement: x == 42")
    print("  verify(x=42):", ok)
    print("  verify(x=43):", bad_ok)


if __name__ == "__main__":
    main()
