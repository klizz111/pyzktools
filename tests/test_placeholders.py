import pytest

from pyzktools.groth16 import api as g16
from pyzktools.plonk import api as pl


class DummyGrothCircuit:
    def r1cs(self):
        return None


class DummyPlonkCircuit:
    def constraints(self):
        return None


def test_groth16_not_implemented():
    with pytest.raises(NotImplementedError):
        g16.setup(DummyGrothCircuit())


def test_plonk_not_implemented():
    with pytest.raises(NotImplementedError):
        pl.setup(DummyPlonkCircuit())
