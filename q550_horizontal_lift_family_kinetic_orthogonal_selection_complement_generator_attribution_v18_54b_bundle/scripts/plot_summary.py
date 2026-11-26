#!/usr/bin/env python3
"""Write diagnostic figures; never hide a nonzero residual as a material torsion."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

def plot(summary,finite,tilt,out):
 out=Path(out)
 for tag in ('original__shared','autonomous__original'):
  rows=sorted((r for r in summary if r['case']==tag),key=lambda r:r['alpha'])
  fig,axes=plt.subplots(2,1,figsize=(10,8),sharex=True)
  x=[r['alpha'] for r in rows]
  axes[0].plot(x,[r['mean_b0_fro'] for r in rows],marker='o')
  axes[0].set_ylabel('Mean complement ||B0||_F')
  axes[0].set_title('Q550 v18.54b: conditional kinetic horizontal lift — '+tag)
  axes[1].plot(x,[r['mean_kinetic_cost'] for r in rows],marker='o')
  axes[1].set_ylabel('Mean Sasaki-type metric lift cost')
  axes[1].set_xlabel('Lift interpolation α: fixed Cartesian V → fixed generalized velocities')
  for a in axes:a.grid(alpha=.25)
  fig.tight_layout();fig.savefig(out/('lift_selection_'+tag+'.png'),dpi=130);plt.close(fig)
 print('V1854B_FIGURES_PASS',flush=True)
