#!/usr/bin/env python3
"""Compact results plots; numerical source is the CSV, not the figure."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

def plot(points,lifts,cases,out):
    tags=sorted({r['case'] for r in points}); tag=tags[0]
    pp=[r for r in points if r['case']==tag]
    names=['cartesian','generalized','semispray','energy_shell','energy_shell_eta_0.5']
    fig,ax=plt.subplots(figsize=(9,5.5))
    for name in names:
        rows=[r for r in lifts if r['case']==tag and r['lift']==name]
        ax.plot([r['xi'] for r in rows],[r['b0_fro'] for r in rows],label=name)
    ax.set_xlabel('xi, model clock (formal continuation beyond 25.6)')
    ax.set_ylabel('Frobenius norm of complementary zero-lag generator')
    ax.set_title('Q550 v18.54c — same source, distinct horizontal lifts')
    ax.legend(fontsize=8);ax.grid(alpha=.2);fig.tight_layout()
    fig.savefig(out/'variational_lift_comparison.png',dpi=150);plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,4.5))
    for tag in tags:
        pp=[r for r in points if r['case']==tag]
        ax.plot([r['xi'] for r in pp],[r['force_curl_analytic'] for r in pp],label=tag)
    ax.axhline(0,ls=':',lw=.8,c='k')
    ax.set_xlabel('xi');ax.set_ylabel('nonpotential q5–r1 curl component')
    ax.set_title('Cross-force integrability defect at frozen drive phase')
    ax.legend(fontsize=7,ncol=2);ax.grid(alpha=.2);fig.tight_layout()
    fig.savefig(out/'variational_nonpotential_curl.png',dpi=150);plt.close(fig)
