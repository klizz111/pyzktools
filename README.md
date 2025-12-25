# pyzktools

纯 Python（不依赖 Sage）实现 Groth16 与 PLONK 的基础工具箱。

> 目前仓库已初始化项目骨架与 API 占位。后续会逐步补齐：有限域、椭圆曲线、配对、FFT、多项式承诺、约束系统等。

## 开发安装

```powershell
python -m pip install -U pip
python -m pip install -e .[dev]
```

## 运行测试

```powershell
pytest
```

## 包结构

- `pyzktools.groth16`：Groth16（占位）
- `pyzktools.plonk`：PLONK（占位）
- `pyzktools.math`：基础数学工具（后续：域/群/多项式等）

## 路线图（高层）

- 有限域（Montgomery）与椭圆曲线（短 Weierstrass）
- BLS12-381（或 BN254）曲线与配对（Miller loop + final exp）
- Groth16：R1CS -> QAP，trusted setup，prove/verify
- PLONK：多项式承诺（KZG），permutation argument，prove/verify

