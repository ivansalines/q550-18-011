#!/usr/bin/env python3
"""Deterministic two-figure audit summary; no data files modified."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def plot(rows,local,finite,out):
    out=Path(out)
    sel=sorted({r['variant'] for r in rows if r['clock_class']=='state_mixed_counterfactual'})
    means={v:np.mean([float(r['clock_vertical_control_fro']) for r in rows if r['variant']==v]) for v in sel}
    corr={v:np.mean([float(r['min_vertical_correction_norm']) for r in rows if r['variant']==v]) for v in sel}
    fig,ax=plt.subplots(figsize=(9,4.8))
    x=np.arange(len(sel))
    ax.bar(x,[means[v] for v in sel]);ax.set_xticks(x,sel,rotation=50,ha='right')
    ax.set_ylabel('Vertical control norm')
    ax.set_title('State-mixed clock: rephasing opens a vertical controller')
    fig.tight_layout();fig.savefig(out/'clock_rephasing_vertical_control.png',dpi=170);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8.6,4.6))
    for q in (1,5):
        v=[x for x in sel if x.startswith(f'tilt_q{q}_p')]
        a=np.array([float(x.rsplit('_p',1)[1].replace('p','.')) for x in v])
        b=np.array([corr[x] for x in v]); order=np.argsort(a)
        ax.loglog(a[order],b[order],marker='o',label=f'Clock tilt along q{q}')
    ax.set_xlabel('Clock mixing amplitude |beta|')
    ax.set_ylabel('Minimum vertical lift correction (Frobenius norm)')
    ax.set_title('Rephasing singularity approaching the passive clock')
    ax.legend();ax.grid(True,which='both',alpha=.2)
    fig.tight_layout();fig.savefig(out/'clock_rephasing_correction_singularity.png',dpi=170);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8.6,4.6))
    for name in ('passive_identity','passive_scale_2','tilt_q5_p0p01','tilt_q5_p0p1'):
        sub=[r for r in finite if r['variant']==name]
        hs=sorted(set(float(r['h']) for r in sub))
        vals=[np.mean([float(r['finite_to_local_error']) for r in sub if abs(float(r['h'])-h)<1e-10]) for h in hs]
        ax.plot(hs,vals,marker='o',label=name)
    ax.set_xlabel('Jacobi horizon h');ax.set_ylabel('Finite-to-local clock rate mismatch')
    ax.set_title('Physical-window finite-horizon clock sensitivity')
    ax.legend(fontsize=8);ax.grid(True,alpha=.2)
    fig.tight_layout();fig.savefig(out/'clock_rephasing_finite_jacobi.png',dpi=170);plt.close(fig)
