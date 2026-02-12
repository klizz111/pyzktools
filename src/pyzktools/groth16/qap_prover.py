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

    def g1_add(self, p: TG1, q: TG1) -> TG1: ...

    def g2_add(self, p: TG2, q: TG2) -> TG2: ...

    def g1_mul(self, p: TG1, s: TF) -> TG1: ...

    def g2_mul(self, p: TG2, s: TF) -> TG2: ...


GroupBackend = PairingBackend


@dataclass(frozen=True)
class Groth16QAPInstance(Generic[TF]):
    qap: QAPEvaluations[TF]

    # Under eval-only contract, caller provides the scalar h(tau) such that:
    #   (A(tau)*B(tau) - C(tau)) = H(tau) * Z(tau)
    # In a normal setup, Z(tau) is absorbed into CRS. Here we pass h_scalar directly.
    h_scalar: TF

    # Number of public inputs (excluding the implicit 1 at index 0).
    # Witness layout is assumed:
    #   witness = [a_0(=1), a_1..a_n_public, a_{n_public+1}..]
    n_public: int


def prove_qap(
    backend: PairingBackend[TF, TG1, TG2, TGT],
    crs: Groth16CRS[TF, TG1, TG2],
    inst: Groth16QAPInstance[TF],
    *,
    witness: Sequence[TF],
    public_inputs: Sequence[TF],
    r: TF,
    s: TF,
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

    if inst.n_public != len(public_inputs):
        raise ValueError("public_inputs length must equal inst.n_public")

    if len(crs.ic_g1) != inst.n_public + 1:
        raise ValueError("CRS ic_g1 length must be n_public + 1")

    # A = [alpha]_1 + sum_i a_i * [A_i(tau)]_1 + r*[delta]_1
    a_lin = backend.msm_g1(list(crs.a_query_g1), list(witness))
    A = backend.g1_add(crs.alpha_g1, a_lin)
    A = backend.g1_add(A, backend.g1_mul(crs.delta_g1, r))

    # B = [beta]_2 + sum_i a_i * [B_i(tau)]_2 + s*[delta]_2
    b_lin = backend.msm_g2(list(crs.b_query_g2), list(witness))
    B = backend.g2_add(crs.beta_g2, b_lin)
    B = backend.g2_add(B, backend.g2_mul(crs.delta_g2, s))

    # C = (sum_{i in private} a_i * L_i) + h_scalar * H + s*A' + r*B' - r*s*delta
    # where:
    #   A' = [alpha]_1 + sum a_i*A_i (without r*delta)
    #   B' = [beta]_1 + sum a_i*B_i in G1 (without s*delta)
    # and L_i are pre-divided by delta in CRS.

    # A' in G1
    A_no_r = backend.g1_add(crs.alpha_g1, backend.msm_g1(list(crs.a_query_g1), list(witness)))

    # B' in G1
    B1_no_s = backend.g1_add(crs.beta_g1, backend.msm_g1(list(crs.b_query_g1), list(witness)))

    # private witness scalars (exclude [0..n_public])
    priv = list(witness[inst.n_public + 1 :])
    if len(priv) != len(crs.l_query_g1):
        raise ValueError("CRS l_query_g1 length must match number of private variables")

    l_term = backend.msm_g1(list(crs.l_query_g1), priv)
    h_term = backend.g1_mul(crs.h_query_g1, inst.h_scalar)

    C = backend.g1_add(l_term, h_term)
    C = backend.g1_add(C, backend.g1_mul(A_no_r, s))
    C = backend.g1_add(C, backend.g1_mul(B1_no_s, r))
    C = backend.g1_add(C, backend.g1_mul(crs.delta_g1, -(r * s)))  # type: ignore[operator]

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

    if len(crs.a_query_g1) != len(crs.b_query_g2) or len(crs.a_query_g1) != len(crs.b_query_g1):
        raise ValueError("CRS A/B query lengths mismatch")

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
