#!/usr/bin/env python3
"""Convergence plots; figure production uses authenticated output only."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def plot(rows,limits,out):
    for tag in ('original__shared','autonomous__original'):
        fig,ax=plt.subplots(figsize=(9,5))
        for mode,label in (('fixed_cartesian_velocity','Fixed Cartesian velocity'),
                           ('fixed_generalized_velocity','Fixed generalized velocity')):
            data=sorted((r for r in rows if r['case']==tag and r['mode']==mode),key=lambda r:r['h'])
            h=np.array([r['h'] for r in data])
            d=np.array([r['difference_to_b0_mean_fro'] for r in data])
            ax.loglog(h,d,'o-',label=label)
        ax.set_xlabel('Tangent horizon h in xi')
        ax.set_ylabel('Mean Frobenius norm of B_h - B_0')
        ax.set_title('Q550 v18.54a: finite-horizon complement vs analytic zero-lag\n'+tag)
        ax.grid(alpha=.25,which='both');ax.legend();fig.tight_layout()
        fig.savefig(out/('zero_lag_spin_scaling_'+tag+'.png'),dpi=150)
        plt.close(fig)
