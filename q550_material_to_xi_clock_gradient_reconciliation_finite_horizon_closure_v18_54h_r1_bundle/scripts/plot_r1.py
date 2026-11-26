#!/usr/bin/env python3
"""Publication-style diagnostic figures; never modify input data."""
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def plot(nodes,selection,finite,means,out):
 out=Path(out)
 fig,ax=plt.subplots(figsize=(9,5.5))
 for name in ('passive_identity','tilt_q1_p0p01','tilt_q5_p0p01'):
  vals=defaultdict(list);old=defaultdict(list)
  for r in finite:
   if r['variant']==name and r['solver_level']==1:
    vals[float(r['h'])].append(r['corrected_xi_vector_error'])
    old[float(r['h'])].append(r['parent_h_old_vector_error'])
  x=sorted(vals)
  ax.loglog(x,[np.mean(vals[h]) for h in x],'-o',label=f'{name}: xi corrected')
  if name!='passive_identity':ax.loglog(x,[np.mean(old[h]) for h in x],'--',alpha=.7,label=f'{name}: old material gradient')
 ax.set(xlabel='Jacobi horizon h (xi units)',ylabel='Mean vector mismatch',title='v18.54h-r1 — Archived Jacobi vectors vs corrected xi source')
 ax.grid(True,which='both',alpha=.25);ax.legend(fontsize=8)
 fig.tight_layout();fig.savefig(out/'clock_xi_gradient_reconciliation_finite_closure.png',dpi=170);plt.close(fig)
 fig,ax=plt.subplots(figsize=(9,5.5))
 for q in (1,5):
  data=defaultdict(list)
  for r in selection:
   if r['direction']==q and r['sign']==1:data[float(r['beta_norm'])].append(r['corrected_minimum_correction_norm'])
  x=sorted(data)
  ax.loglog(x,[np.mean(data[b]) for b in x],'-o',label=f'q{q}: corrected xi gradient')
 ax.set(xlabel='Tilt magnitude |beta|',ylabel='Minimum Frobenius correction norm',title='v18.54h-r1 — Bounded clock tilt after xi gradient correction')
 ax.grid(True,which='both',alpha=.25);ax.legend()
 fig.tight_layout();fig.savefig(out/'clock_xi_gradient_corrected_bounded_selection.png',dpi=170);plt.close(fig)
 fig,ax=plt.subplots(figsize=(9,5.5))
 groups=defaultdict(list)
 for r in nodes:groups[r['case']].append(r)
 for case,rr in sorted(groups.items()):
  ax.semilogy([r['xi'] for r in rr],[max(r['fd_1e5_fro'],1e-18) for r in rr],'-o',markersize=3,label=case)
 ax.set(xlabel='Physical xi',ylabel='Frobenius discrepancy',title='v18.54h-r1 — Independent central FD of d_z(dq/dxi)')
 ax.grid(True,which='both',alpha=.25);ax.legend(fontsize=7,ncol=2)
 fig.tight_layout();fig.savefig(out/'clock_xi_gradient_independent_fd_validation.png',dpi=170);plt.close(fig)
