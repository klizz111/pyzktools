# pyzktools

一个zkSNARK工具箱

## FEATURES

+ Groth16
+ PLONK (TODO)
+ R1CS/算术化工具（TODO）
+ TRUSTED SETUP （TODO）

## 安装

### 安装（开发/本地）

```powershell
python -m pip install -U pip
python -m pip install -e .
```

### 安装开发依赖

```powershell
python -m pip install -e ".[dev]"
```

### 启用 BLS12-381

```powershell
python -m pip install -e ".[pyecc]"
```

或同时安装：

```powershell
python -m pip install -e ".[dev,pyecc]"
```

## License

MIT

## Thanks

+ [py_ecc]()
