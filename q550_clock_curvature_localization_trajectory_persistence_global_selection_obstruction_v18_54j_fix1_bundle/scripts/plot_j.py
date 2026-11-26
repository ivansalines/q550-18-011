#!/usr/bin/env python3
"""Original noninteractive research diagnostics. Exact values live in CSV."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict

def plots(single,summary,fits,out):
 d=defaultdict(list)
 for r in single:d[float(r['width'])].append(r)
 fig,ax=plt.subplots(figsize=(9,5.3))
 for w,rows in sorted(d.items()):
  rows=sorted(rows,key=lambda r:float(r['xi']))
  ax.plot([float(r['xi']) for r in rows],[float(r['source_ratio']) for r in rows],label=f'w={w:g}')
 ax.axhline(.1,ls='--',alpha=.7);ax.axhline(.5,ls=':',alpha=.7)
 ax.set(xlabel='Physical xi (interpolated trajectory)',ylabel='Clock source / passive-clock source',title='Q550 v18.54j — single-anchor cancellation persistence')
 ax.set_ylim(bottom=0);ax.legend(ncol=2);fig.tight_layout();fig.savefig(out/'single_anchor_curvature_persistence.png',dpi=160);plt.close(fig)
 fig,ax=plt.subplots(figsize=(8,5))
 rows=sorted(summary,key=lambda r:float(r['width']))
 ww=[float(r['width']) for r in rows]
 ax.plot(ww,[float(r['connected_width_ratio_le_0p1_xi']) for r in rows],'o-',label='Source ratio <= 0.1')
 ax.plot(ww,[float(r['connected_width_ratio_le_0p5_xi']) for r in rows],'s-',label='Source ratio <= 0.5')
 ax.set(xlabel='Gaussian geometric width w',ylabel='Connected cancellation extent in xi',title='Q550 v18.54j — localized cancellation width')
 ax.legend();fig.tight_layout();fig.savefig(out/'curvature_persistence_width_scaling.png',dpi=160);plt.close(fig)
 fig,ax=plt.subplots(figsize=(8,5))
 for n in sorted({int(r['n_centers']) for r in fits}):
  rows=sorted((r for r in fits if int(r['n_centers'])==n),key=lambda r:float(r['width']))
  ax.plot([float(r['width']) for r in rows],[float(r['holdout_rms_ratio']) for r in rows],'o-',label=f'{n} centers')
 ax.set(xlabel='Gaussian width w',ylabel='Holdout RMS source ratio',title='Q550 v18.54j — finite stitched-clock selection')
 ax.legend();fig.tight_layout();fig.savefig(out/'stitched_clock_holdout.png',dpi=160);plt.close(fig)
