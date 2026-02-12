from __future__ import annotations

from dataclasses import dataclass


def _mod(x: int, p: int) -> int:
    return x % p


@dataclass(frozen=True)
class MockField:
    """A tiny prime field used as exponent field for the mock groups."""

    p: int

    def elt(self, x: int) -> "F":
        return F(_mod(x, self.p), self)


@dataclass(frozen=True)
class F:
    v: int
    field: MockField

    def __add__(self, other: "F") -> "F":
        self._chk(other)
        return F(_mod(self.v + other.v, self.field.p), self.field)

    def __sub__(self, other: "F") -> "F":
        self._chk(other)
        return F(_mod(self.v - other.v, self.field.p), self.field)

    def __mul__(self, other: "F") -> "F":
        self._chk(other)
        return F(_mod(self.v * other.v, self.field.p), self.field)

    def __neg__(self) -> "F":
        return F(_mod(-self.v, self.field.p), self.field)

    def inv(self) -> "F":
        if self.v == 0:
            raise ZeroDivisionError("0 has no inverse")
        # Fermat
        return F(pow(self.v, self.field.p - 2, self.field.p), self.field)

    def __truediv__(self, other: "F") -> "F":
        return self * other.inv()

    def _chk(self, other: "F") -> None:
        if self.field.p != other.field.p:
            raise ValueError("field mismatch")


@dataclass(frozen=True)
class G1:
    """Mock G1 element: represented by an exponent a where element = g1^a."""

    a: F

    def __add__(self, other: "G1") -> "G1":
        self._chk(other)
        return G1(self.a + other.a)

    def __sub__(self, other: "G1") -> "G1":
        self._chk(other)
        return G1(self.a - other.a)

    def __mul__(self, s: F) -> "G1":
        self._chk_scalar(s)
        return G1(self.a * s)

    def _chk(self, other: "G1") -> None:
        self._chk_scalar(other.a)

    def _chk_scalar(self, s: F) -> None:
        if s.field.p != self.a.field.p:
            raise ValueError("field mismatch")


@dataclass(frozen=True)
class G2:
    """Mock G2 element: represented by an exponent b where element = g2^b."""

    b: F

    def __add__(self, other: "G2") -> "G2":
        self._chk(other)
        return G2(self.b + other.b)

    def __sub__(self, other: "G2") -> "G2":
        self._chk(other)
        return G2(self.b - other.b)

    def __mul__(self, s: F) -> "G2":
        self._chk_scalar(s)
        return G2(self.b * s)

    def _chk(self, other: "G2") -> None:
        self._chk_scalar(other.b)

    def _chk_scalar(self, s: F) -> None:
        if s.field.p != self.b.field.p:
            raise ValueError("field mismatch")


@dataclass(frozen=True)
class GT:
    """Mock target group: element = gt^t."""

    t: F

    def __mul__(self, other: "GT") -> "GT":
        self._chk(other)
        return GT(self.t + other.t)

    def __truediv__(self, other: "GT") -> "GT":
        self._chk(other)
        return GT(self.t - other.t)

    def __pow__(self, s: F) -> "GT":
        self._chk_scalar(s)
        return GT(self.t * s)

    def _chk(self, other: "GT") -> None:
        self._chk_scalar(other.t)

    def _chk_scalar(self, s: F) -> None:
        if s.field.p != self.t.field.p:
            raise ValueError("field mismatch")


@dataclass(frozen=True)
class MockPairingBackend:
    """A bilinear pairing backend suitable for testing equations.

    - Group law is additive in exponent space.
    - Pairing: e(g1^a, g2^b) = gt^(a*b)

    This is NOT cryptographically secure.
    """

    field: MockField

    def f(self, x: int) -> F:
        return self.field.elt(x)

    def g1(self, a: int | F) -> G1:
        aa = a if isinstance(a, F) else self.f(a)
        return G1(aa)

    def g2(self, b: int | F) -> G2:
        bb = b if isinstance(b, F) else self.f(b)
        return G2(bb)

    def gt(self, t: int | F) -> GT:
        tt = t if isinstance(t, F) else self.f(t)
        return GT(tt)

    def pairing(self, p: G1, q: G2) -> GT:
        # a*b in exponent
        return GT(p.a * q.b)

    def g1_add(self, p: G1, q: G1) -> G1:
        return p + q

    def g2_add(self, p: G2, q: G2) -> G2:
        return p + q

    def g1_mul(self, p: G1, s: F) -> G1:
        return p * s

    def g2_mul(self, p: G2, s: F) -> G2:
        return p * s

    def msm_g1(self, bases: list[G1], scalars: list[F]) -> G1:
        if len(bases) != len(scalars):
            raise ValueError("msm length mismatch")
        acc = self.g1(0)
        for b, s in zip(bases, scalars, strict=True):
            acc = acc + (b * s)
        return acc

    def msm_g2(self, bases: list[G2], scalars: list[F]) -> G2:
        if len(bases) != len(scalars):
            raise ValueError("msm length mismatch")
        acc = self.g2(0)
        for b, s in zip(bases, scalars, strict=True):
            acc = acc + (b * s)
        return acc
