#!/usr/bin/env python3
"""Static diagnostics for rank and Jacobi first-order convergence."""
from pathlib import Path
import numpy as np

def plot(local,finite,out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    tags=sorted({r['case'] for r in local})
    fig,ax=plt.subplots(figsize=(9,5.2))
    for tag in tags:
        rows=[r for r in local if r['case']==tag]
        ax.plot([r['xi'] for r in rows],[r['clock_source_fro'] for r in rows],marker='.',label=tag)
    ax.set(title='Q550 v18.54f | noncompensable clock-source norm, physical window',xlabel='xi',ylabel='||E A L||, model-conditioned')
    ax.legend(fontsize=7,ncol=2);ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig(out/'clock_source_physical_window.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,5))
    for tag in tags:
        rows=[r for r in finite if r['case']==tag and r['lift']=='cartesian']
        hs=sorted({r['h'] for r in rows})
        errs=[np.mean([r['finite_clock_first_order_error'] for r in rows if abs(r['h']-h)<1e-10]) for h in hs]
        ax.loglog(hs,errs,marker='o',label=tag)
    ax.set(title='Archived Jacobi map vs infinitesimal clock source',xlabel='xi horizon h',ylabel='||E L_flow/h - E A L_initial||_F')
    ax.legend(fontsize=7,ncol=2);ax.grid(alpha=.25,which='both')
    fig.tight_layout();fig.savefig(out/'clock_source_finite_first_order_convergence.png',dpi=160);plt.close(fig)
