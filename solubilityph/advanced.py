"""Advanced analytics shared by every Pharma Labs application.

These are deterministic, inspectable implementations of methods commonly found
in commercial PK/PD and bioanalysis suites: non-compartmental analysis,
multiple-dose superposition, Monte Carlo simulation, bootstrap confidence
intervals, allometric scaling, dose proportionality and assay validation.
"""

from __future__ import annotations

import math
import numpy as np


def _arrays(times, concentrations):
    t = np.asarray(times, dtype=float)
    c = np.asarray(concentrations, dtype=float)
    if t.ndim != 1 or c.ndim != 1 or t.size != c.size or t.size < 2:
        raise ValueError("times and concentrations must be equal-length vectors")
    return t, c


def auc_trapezoidal(times, concentrations):
    t, c = _arrays(times, concentrations)
    return float(np.trapezoid(c, t))


def terminal_half_life(times, concentrations, points=3):
    t, c = _arrays(times, concentrations)
    if points < 2:
        raise ValueError("points must be at least 2")
    start = max(0, t.size - max(points, 2))
    tail_t = t[start:]
    tail_c = c[start:]
    if np.any(tail_c <= 0):
        raise ValueError("terminal concentrations must be positive")
    slope, _ = np.polyfit(tail_t, np.log(tail_c), 1)
    if slope >= 0:
        raise ValueError("terminal phase is not declining")
    return math.log(2) / -slope


def nca(times, concentrations, dose):
    """Non-compartmental analysis summary for a single dose."""
    t, c = _arrays(times, concentrations)
    if dose <= 0:
        raise ValueError("dose must be positive")
    cmax = float(c.max())
    tmax = float(t[int(c.argmax())])
    auc_t = auc_trapezoidal(t, c)
    half_life = terminal_half_life(t, c)
    auc_inf = auc_t + cmax / (math.log(2) / half_life)
    cl = dose / auc_inf
    mrt = auc_t / max(auc_t, 1e-12) * float(np.trapezoid(t * c, t) / auc_t)
    return {
        "Cmax": cmax, "Tmax": tmax, "AUC_0_t": auc_t,
        "AUC_0_inf": auc_inf, "terminal_half_life": half_life,
        "clearance": cl, "apparent_Vd": cl * half_life / math.log(2),
        "MRT": mrt,
    }


def superposition(times, single_times, single_conc, dose, tau, reference_dose=None):
    """Predict multiple-dose concentrations by linear superposition."""
    t, _ = _arrays(times, times)
    st, sc = _arrays(single_times, single_conc)
    scale = dose / reference_dose if reference_dose else 1.0
    result = []
    for time in t:
        total = 0.0
        k = 0
        while k * tau <= time:
            local = time - k * tau
            if local <= st[-1]:
                total += scale * float(np.interp(local, st, sc))
            k += 1
        result.append(total)
    return result


def monte_carlo(base, cv, n=1000, seed=0):
    """Log-normal-ish variability simulation with bounded quantiles."""
    if base <= 0 or cv < 0 or n < 2:
        raise ValueError("base>0, cv>=0, n>=2 required")
    rng = np.random.default_rng(seed)
    values = rng.normal(base, base * cv, int(n))
    values = np.clip(values, 0, None)
    return {
        "mean": float(values.mean()), "sd": float(values.std(ddof=1)),
        "p5": float(np.percentile(values, 5)),
        "p50": float(np.percentile(values, 50)),
        "p95": float(np.percentile(values, 95)),
        "n": int(n),
    }


def bootstrap_ci(values, n=1000, ci=0.9, seed=0):
    """Percentile bootstrap confidence interval for the mean."""
    x = np.asarray(values, dtype=float)
    if x.size < 2:
        raise ValueError("need at least two values")
    rng = np.random.default_rng(seed)
    draws = rng.choice(x, size=(int(n), x.size), replace=True).mean(axis=1)
    lower = (1 - ci) / 2 * 100
    upper = 100 - lower
    return {"mean": float(x.mean()),
            "lower": float(np.percentile(draws, lower)),
            "upper": float(np.percentile(draws, upper)),
            "ci": ci}


def allometric(y_ref, weight_ref, weight, exponent=0.75):
    if weight_ref <= 0 or weight <= 0:
        raise ValueError("weights must be positive")
    return y_ref * (weight / weight_ref) ** exponent


def dose_proportionality(doses, measures):
    d = np.asarray(doses, float); m = np.asarray(measures, float)
    if d.size < 2 or d.size != m.size or np.any(d <= 0) or np.any(m <= 0):
        raise ValueError("need positive paired observations")
    slope, intercept = np.polyfit(np.log(d), np.log(m), 1)
    return {"exponent": float(slope), "multiplier": float(np.exp(intercept)),
            "interpretation": "dose-proportional" if 0.8 <= slope <= 1.2 else "non-proportional"}


def assay_validation(measured, nominal):
    a = np.asarray(measured, float); b = np.asarray(nominal, float)
    if a.size != b.size or b.size == 0 or np.any(b == 0):
        raise ValueError("paired non-zero nominal values required")
    pct = (a - b) / b * 100
    return {"bias_pct": float(pct.mean()),
            "accuracy_pct": float(100 - np.abs(pct).mean()),
            "precision_cv_pct": float(np.std(pct, ddof=1) / abs(pct.mean()) * 100)
            if pct.size > 1 and pct.mean() != 0 else 0.0}
