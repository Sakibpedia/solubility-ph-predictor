"""Henderson-Hasselbalch solubility approximation."""
from __future__ import annotations
import numpy as np

def solubility(ph, pka, s0, kind="base"):
    if s0 <= 0: raise ValueError("S0 must be positive")
    kind = kind.lower()
    if kind not in ("acid", "base"): raise ValueError("kind must be acid or base")
    exponent = ph-pka if kind == "acid" else pka-ph
    return s0*(1+10.0**float(np.clip(exponent, -12, 12)))

def profile(ph_values, pka, s0, kind="base"):
    return [float(solubility(p, pka, s0, kind)) for p in ph_values]

def analyze():
    ph = np.linspace(1, 8, 8)
    return {"model": "pH solubility", "pKa": 7.0, "intrinsic_solubility": 0.1,
            "kind": "base", "pH": [round(float(p), 1) for p in ph],
            "solubility_mg_mL": [round(v, 3) for v in profile(ph, 7, 0.1, "base")]}
