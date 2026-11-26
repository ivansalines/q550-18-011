#!/usr/bin/env python3
"""Noninteractive plots, no imported historical plot() names."""
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def plot(reg,caps,nonun,bumps,out):
    # Chart 1: K_min vs epsilon for two representative regular families.
    fig,ax=plt.subplots(figsize=(9,5.5))
    for fam in ['affine_q1','affine_q5','sin_q1_k2','rational_q5']:
        pts=defaultdict(list)
        for r in reg:
            if r['family']==fam and r['minimum_correction_norm'] is not None:
                pts[r['epsilon']].append(float(r['minimum_correction_norm']))
        xs=sorted(pts)
        if xs:ax.plot(xs,[np.median(pts[x]) for x in xs],marker='o',label=fam)
    ax.set_xscale('log');ax.set_yscale('log');ax.grid(True,which='both',alpha=.25)
    ax.set_xlabel('epsilon, global C2 derivative envelope');ax.set_ylabel('median minimum vertical correction (declared norm)')
    ax.set_title('Q550 v18.54i — correction cost for uniformly regular clocks')
    ax.legend(fontsize=9);fig.tight_layout();fig.savefig(out/'uniform_C2_regular_clock_correction_cost.png',dpi=150);plt.close(fig)
    # Chart 2: actual lower and conservative certified lower bound vs epsilon, M=100.
    fig,ax=plt.subplots(figsize=(9,5.5))
    for fam in ['affine_q1','sin_q1_k2']:
        pts=defaultdict(list)
        for r in caps:
            if r['family']==fam and float(r['cap'])==100:
                pts[r['epsilon']].append((float(r['exact_best_residual']),float(r['conservative_lower_bound'])))
        xs=sorted(pts)
        ax.plot(xs,[min(v[0] for v in pts[x]) for x in xs],marker='o',label=fam+' exact min')
        ax.plot(xs,[min(v[1] for v in pts[x]) for x in xs],linestyle='--',label=fam+' conservative min')
    ax.set_xscale('log');ax.grid(True,which='both',alpha=.25)
    ax.set_xlabel('epsilon');ax.set_ylabel('minimum residual at ||K||F <= 100')
    ax.set_title('Q550 v18.54i — bounded vertical-selection residual')
    ax.legend(fontsize=9);fig.tight_layout();fig.savefig(out/'uniform_C2_bounded_selection_lower_bounds.png',dpi=150);plt.close(fig)
    # Chart 3: constructed curvature counterexample: grad small, Hessian nonvanishing.
    fig,ax=plt.subplots(figsize=(9,5.5))
    case='original__shared'; t=14.471
    arr=sorted([r for r in bumps if r['case']==case and abs(float(r['xi'])-t)<1e-8],key=lambda r:float(r['width']))
    xs=[float(r['width']) for r in arr]
    if not xs:raise RuntimeError('NO_ANCHOR_PLOT_ROWS')
    ax.plot(xs,[float(r['analytic_global_grad_bound']) for r in arr],marker='o',label='global gradient upper bound')
    ax.plot(xs,[float(r['hessian_operator_norm']) for r in arr],marker='s',label='local Hessian norm')
    ax.plot(xs,[float(r['source_norm']) for r in arr],marker='^',label='local clock source after curvature')
    ax.set_xscale('log');ax.grid(True,which='both',alpha=.25)
    ax.set_xlabel('localized Gaussian width');ax.set_ylabel('norm in declared coordinates')
    ax.set_title('One-node counterexample: C1 small, not C2 small')
    ax.legend(fontsize=9);fig.tight_layout();fig.savefig(out/'localized_clock_curvature_counterexample.png',dpi=150);plt.close(fig)
