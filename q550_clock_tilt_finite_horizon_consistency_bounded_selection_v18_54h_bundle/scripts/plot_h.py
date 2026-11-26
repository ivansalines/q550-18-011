#!/usr/bin/env python3
"""Only three stand-alone plots, explicitly imported by full absolute path."""
from __future__ import annotations
from pathlib import Path
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def plot(selection,bounded,mono,finite,fit,out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 # 1. Divergence of correction vs epsilon
 fig,ax=plt.subplots(figsize=(8.0,5.1))
 for d in (1,5):
  eps=sorted(set(float(r['beta_norm']) for r in selection if r['direction']==d))
  values=[float(np.median([r['minimum_correction_norm'] for r in selection if r['direction']==d and np.isclose(r['beta_norm'],e)])) for e in eps]
  ax.loglog(eps,values,'o-',label=f'tilt q{d}')
 ax.set(xlabel='Clock tilt magnitude |beta|',ylabel='Minimum vertical correction (declared norm)',
        title='Q550 v18.54h — Clock-tilt bounded selection')
 ax.grid(True,which='both',alpha=.25);ax.legend();fig.tight_layout()
 fig.savefig(out/'clock_tilt_bounded_correction.png',dpi=160);plt.close(fig)
 # 2. Finite h vector error, two tolerances
 fig,ax=plt.subplots(figsize=(8.0,5.1))
 for name in ['passive_identity','tilt_q1_p0p01','tilt_q5_p0p01']:
  for lev,ls in ((0,'--'),(1,'-')):
   grp=[r for r in finite if r['variant']==name and r['solver_level']==lev]
   hs=sorted(set(float(r['h']) for r in grp))
   er=[float(np.median([r['vector_error'] for r in grp if np.isclose(r['h'],h)])) for h in hs]
   ax.loglog(hs,er,'o'+ls,label=f'{name}, tolerance {lev+1}')
 ax.set(xlabel='Jacobi horizon h (physical xi)',ylabel='Median vector error vs local source',
        title='Q550 v18.54h — Finite-horizon convergence')
 ax.grid(True,which='both',alpha=.25);ax.legend(fontsize=7);fig.tight_layout()
 fig.savefig(out/'clock_tilt_jacobi_vector_convergence.png',dpi=160);plt.close(fig)
 # 3. Monotonicity envelope
 fig,ax=plt.subplots(figsize=(8.0,5.1))
 for case in sorted(set(r['case'] for r in mono)):
  dat=sorted([r for r in mono if r['case']==case],key=lambda r:r['xi'])
  ax.plot([r['xi'] for r in dat],[r['uniform_tilt_0p1_margin'] for r in dat],label=case)
 ax.axhline(0,color='k',lw=1,alpha=.4)
 ax.set(xlabel='Physical xi',ylabel='theta_dot - 0.1 ||q_dot||',
        title='Q550 v18.54h — Sufficient monotonicity margin (trace-conditioned)')
 ax.grid(True,alpha=.25);ax.legend(fontsize=6);fig.tight_layout()
 fig.savefig(out/'clock_tilt_physical_monotonicity_margin.png',dpi=160);plt.close(fig)
