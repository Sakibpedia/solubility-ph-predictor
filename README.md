# solubility-ph-predictor

Predict how pH changes the solubility of weak acids and weak bases.

**Author:** S M Nazmuz Sakib <sakibpedia@gmail.com>  
**Copyright:** © 2026 S M Nazmuz Sakib. MIT licensed.

## Why this tool exists

A weakly basic drug can be far more soluble in the stomach than in the intestine. Henderson-Hasselbalch approximations explain the direction and size of the change.

## Model / method

`Acid: S = S0(1+10^(pH-pKa)); Base: S = S0(1+10^(pKa-pH))`

## Detailed use cases

See [docs/USE_CASES.md](docs/USE_CASES.md) for four worked scenarios with
inputs, interpretation, and caveats.

## Quick start (Python)

```python
from solubilityph import analyze
print(analyze())
```

## Quick start (Windows exe)

```powershell
.\dist\solubility-ph-predictor\solubility-ph-predictor.exe --json result.json
```

## Visuals

- Diagram: `docs/images/solubility-ph-predictor-workflow.svg`
- Demo video: `docs/videos/solubility-ph-predictor-demo.mp4`

## Safety and scope

Research and teaching software only. It is **not** a medical device and must
not be used to make patient-specific dosing or treatment decisions. All outputs
require review by a qualified professional.

## Full application

Complete CLI application with eight commands (`demo`, `functions`, `run`, `batch`, `report`, `config`, `about`, `version`), CSV batch processing, JSON job files, HTML reporting and optional logging. See [docs/CLI_GUIDE.md](docs/CLI_GUIDE.md).

```powershell
.\solubility-ph-predictor.exe --help
.\solubility-ph-predictor.exe functions
.\solubility-ph-predictor.exe demo --json result.json
```

## Tests

```bash
python -m pytest -q
```
