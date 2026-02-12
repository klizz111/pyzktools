from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, Sequence, TypeVar


TScalar = TypeVar("TScalar")
TG1 = TypeVar("TG1")
TG2 = TypeVar("TG2")


@dataclass(frozen=True)
class QAPEvaluations(Generic[TScalar]):
    """QAP evaluations at tau.

    We use the common Groth16 notation:
    - For each variable i (including 0/1 constant and public inputs), we have A_i(tau), B_i(tau), C_i(tau)

    The prover uses witness assignment a_i and forms:
      A(tau) = sum_i a_i * A_i(tau)
      B(tau) = sum_i a_i * B_i(tau)
      C(tau) = sum_i a_i * C_i(tau)

    This struct intentionally skips polynomial forms.
    """

    a: Sequence[TScalar]
    b: Sequence[TScalar]
    c: Sequence[TScalar]

    def __post_init__(self) -> None:
        n = len(self.a)
        if len(self.b) != n or len(self.c) != n:
            raise ValueError("QAP vectors length mismatch")


@dataclass(frozen=True)
class Groth16CRS(Generic[TScalar, TG1, TG2]):
    """A CRS tailored for QAP-evaluation-only proving.

    Minimal set for a standard Groth16 proof (A,B,C) in evaluation form.

    NOTE: This is a contract for *inputs*; callers can generate these however they want.
    """

    # Verification-key elements
    # [alpha]_1, [beta]_2, [beta]_1, [gamma]_2, [delta]_2, [delta]_1
    alpha_g1: TG1
    beta_g2: TG2
    beta_g1: TG1
    gamma_g2: TG2
    delta_g2: TG2
    delta_g1: TG1

    # Prover query vectors
    # - a_query_g1[i] corresponds to [A_i(tau)]_1
    # - b_query_g1[i] corresponds to [B_i(tau)]_1
    # - b_query_g2[i] corresponds to [B_i(tau)]_2
    a_query_g1: Sequence[TG1]
    b_query_g1: Sequence[TG1]
    b_query_g2: Sequence[TG2]

    # l_query_g1: for private variables only (i > n_public), already divided by delta
    # This corresponds to the common "L" or "h" query in implementations.
    l_query_g1: Sequence[TG1]

    # h_query_g1: query for H(tau)*Z(tau)/delta in G1 (one basis per coefficient if using poly form).
    # Under our eval-only contract we accept a single group element basis to be scaled by h_scalar.
    h_query_g1: TG1

    # For public inputs, verifiers need IC in G1:
    # vk_x = IC[0] + sum_{j} input_j * IC[j+1]
    ic_g1: Sequence[TG1]


@dataclass(frozen=True)
class Groth16Proof(Generic[TG1, TG2]):
    a: TG1
    b: TG2
    c: TG1
