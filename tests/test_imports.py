def test_imports():
    import pyzktools
    import pyzktools.groth16
    import pyzktools.plonk
    import pyzktools.backends.mock

    assert isinstance(pyzktools.__version__, str)
