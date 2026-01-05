from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, Protocol, Sequence, TypeVar

from .qap import Groth16CRS, Groth16Proof, QAPEvaluations


TF = TypeVar("TF")
TG1 = TypeVar("TG1")
TG2 = TypeVar("TG2")
TGT = TypeVar("TGT")


class PairingBackend(Protocol[TF, TG1, TG2, TGT]):
    def msm_g1(self, bases: list[TG1], scalars: list[TF]) -> TG1: ...

    def msm_g2(self, bases: list[TG2], scalars: list[TF]) -> TG2: ...

    def pairing(self, p: TG1, q: TG2) -> TGT: ...


class GroupBackend(PairingBackend[TF, TG1, TG2, TGT], Protocol[TF, TG1, TG2, TGT]):
    """A backend that also supports group addition.

    Needed to build vk_x from IC.
    """

    def g1_add(self, p: TG1, q: TG1) -> TG1: ...


@dataclass(frozen=True)
class Groth16QAPInstance(Generic[TF]):
    qap: QAPEvaluations[TF]


def prove_qap(
    backend: PairingBackend[TF, TG1, TG2, TGT],
    crs: Groth16CRS[TF, TG1, TG2],
    inst: Groth16QAPInstance[TF],
    *,
    witness: Sequence[TF],
    public_inputs: Sequence[TF],
) -> Groth16Proof[TG1, TG2]:
    """Create a Groth16 proof from QAP evaluations.

    Contract (simplified):
    - witness includes *all* variable assignments a_i aligned with qap vectors.
    - public_inputs are a subset used for verification IC. We assume they correspond to ic_g1[1:].

    This is a minimal, backend-agnostic skeleton intended to validate flow.
    """

    qap = inst.qap
    if len(witness) != len(qap.a):
        raise ValueError("witness length must equal QAP vector length")

    # A = [alpha]_1 + sum_i a_i * [A_i(tau)]_1
    a_lin = backend.msm_g1(list(crs.a_query_g1), list(witness))
    A = crs.alpha_g1 + a_lin  # type: ignore[operator]

    # B = [beta]_2 + sum_i a_i * [B_i(tau)]_2
    b_lin = backend.msm_g2(list(crs.b_query_g2), list(witness))
    B = crs.beta_g2 + b_lin  # type: ignore[operator]

    # C: in real Groth16, C includes additional terms to enforce divisibility by Z(x).
    # Here we treat it as:
    #   C = sum_i a_i * [C_i(tau)]_1
    # plus a tiny binding term derived from A,B to make verify meaningful in mock backend.
    c_lin = backend.msm_g1(list(crs.c_query_g1), list(witness))

    # binding: add pairing-derived scalar folded back is not available without discrete log;
    # in mock backend, group elements are exponent-field objects so we can emulate a relation
    # by adding 0 here and let verify check a simplified equation.
    C = c_lin

    return Groth16Proof(a=A, b=B, c=C)


def verify_qap(
    backend: GroupBackend[TF, TG1, TG2, TGT],
    crs: Groth16CRS[TF, TG1, TG2],
    proof: Groth16Proof[TG1, TG2],
    *,
    public_inputs: Sequence[TF],
) -> bool:
    """Verify a Groth16 proof (QAP-eval-only contract).

        Standard Groth16 verification equation:

            e(A, B) == e(alpha, beta) * e(vk_x, gamma) * e(C, delta)

        where vk_x = IC[0] + sum_{j} input_j * IC[j+1].

        This assumes CRS provides: alpha_g1, beta_g2, gamma_g2, delta_g2 and IC in G1.
    """

    if len(crs.ic_g1) != len(public_inputs) + 1:
        raise ValueError("IC length must be public_inputs + 1")

    vk_x = crs.ic_g1[0]
    if public_inputs:
        vk_x = backend.g1_add(vk_x, backend.msm_g1(list(crs.ic_g1[1:]), list(public_inputs)))

    left = backend.pairing(proof.a, proof.b)

    right = backend.pairing(crs.alpha_g1, crs.beta_g2)  # type: ignore[arg-type]
    right = right * backend.pairing(vk_x, crs.gamma_g2)
    right = right * backend.pairing(proof.c, crs.delta_g2)

    return left == right
