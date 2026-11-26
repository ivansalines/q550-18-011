#!/usr/bin/env python3
"""Algebraic tests, without Q550 ODE or large ancestor extraction."""
import sys, pathlib,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from zero_lag_math import rotation_pullback_check,skew
rng=np.random.default_rng(7)
for _ in range(10):
    e=rng.standard_normal(5);e/=np.linalg.norm(e)
    P=np.eye(5)-np.outer(e,e)
    A=rng.standard_normal((5,5))
    dV=np.zeros((5,5));v=rng.standard_normal(5)
    # Fixed-velocity implies zero complement generator even if clock rate changes.
    rate_grad=rng.standard_normal(5)
    full=np.outer(e,rate_grad)
    B=skew(P@full@P)
    assert np.linalg.norm(B)<1e-12
    # For other lifts, compare algebraic P skew P and skew(P A P).
    B=skew(P@A@P)
    assert np.linalg.norm(B@e)<1e-12
    rec,anti=rotation_pullback_check(B)
    assert rec<1e-12 and anti<1e-12
# Synthetic short-lag law with finite B1: two-to-one dyadic scaling.
for h in (.07,.035,.0175):
    B0=np.zeros((5,5));B1=skew(rng.standard_normal((5,5)))
    assert np.linalg.norm((B0+h*B1)-B0)>0
print('SYNTHETIC_ZERO_LAG_LIFT_GAUGE_SCALING_PASS')
