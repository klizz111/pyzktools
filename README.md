# pyzktools

A zk-SNARK toolkit

## FEATURES

+ Groth16
+ PLONK (TODO)
+ R1CS/Arithmetic（TODO）
+ TRUSTED SETUP （TODO）

## Installation

### Basic

```bash
python -m pip install -e .
```

### Development

```bash
python -m pip install -e ".[dev]"
```

### Activate BLS12-381

```bash
python -m pip install -e ".[pyecc]"
```

or install both dev dependencies and BLS12-381 support:

```bash
python -m pip install -e ".[dev,pyecc]"
```

## Examples

Groth16（QAP-eval-only）：

```bash
python examples/groth16_qap_mock.py
```

"a^2 + b^2 = c^2" demo（QAP-eval-only）：

```bash
python examples/groth16_pythagorean.py

Groth16（QAP-eval-only）pairing （BLS12-381 via py_ecc）：

```bash
python -m pip install -e ".[pyecc]"
python examples/groth16_pairing_identity.py
```

## License

MIT

## Thanks

+ [py_ecc]()
+ [SnarkJS](https://github.com/iden3/snarkjs)
