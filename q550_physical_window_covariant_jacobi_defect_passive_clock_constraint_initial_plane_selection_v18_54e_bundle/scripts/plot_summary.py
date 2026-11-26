#!/usr/bin/env python3
"""Original figure generator; visualization is not a separate scientific test."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def plot(local,candidates,frontier,metrics,out):
    tag='original__shared'
    fig,ax=plt.subplots(figsize=(10,5.5))
    lifts=sorted({r['lift'] for r in local})
    for lift in lifts:
        rows=sorted((r for r in local if r['case']==tag and r['lift']==lift),key=lambda r:r['xi'])
        ax.plot([r['xi'] for r in rows],[r['C_physical_frame_fro'] for r in rows],label=lift)
    ax.axvline(25.6,linestyle='--',linewidth=1,label='physical source boundary xi=25.6')
    ax.set(xlabel='physical xi',ylabel='norm in declared 5+5+1 state frame',
       title='Q550 v18.54e | Local Jacobi compatibility: physical window only')
    ax.legend(fontsize=8,ncol=2);fig.tight_layout();fig.savefig(out/'physical_window_local_covariant_norms.png',dpi=160);plt.close(fig)

    subset=[r for r in candidates if r['case']==tag and abs(r['xi']-sorted({v['xi'] for v in candidates if v['case']==tag})[3])<1e-8 and abs(r['h']-.035)<1e-10]
    if len(subset)>0:
        fig,ax=plt.subplots(figsize=(9,6))
        ax.scatter([r['jacobi_rate'] for r in subset],[r['clock_rate'] for r in subset],s=38,alpha=.5,label='sampled planes')
        front= [r for r in frontier if r['case']==tag and abs(r['xi']-subset[0]['xi'])<1e-8 and abs(r['h']-subset[0]['h'])<1e-10]
        ax.scatter([r['jacobi_rate'] for r in front],[r['clock_rate'] for r in front],marker='x',s=90,label='nondominated planes')
        for r in front:
            ax.annotate(r['candidate'],(r['jacobi_rate'],r['clock_rate']),fontsize=6,xytext=(3,3),textcoords='offset points')
        ax.set(xlabel='physical-frame Jacobi defect rate',ylabel='passive-clock leakage rate',
            title='Q550 v18.54e | Initial-plane constrained Pareto frontier')
        ax.legend();fig.tight_layout();fig.savefig(out/'physical_window_initial_plane_pareto.png',dpi=160);plt.close(fig)
    else:raise RuntimeError('PARETO_PLOT_SOURCE_EMPTY')

    fig,ax=plt.subplots(figsize=(9,5.5))
    rows=[r for r in metrics if r['case']==tag and abs(r['h']-.035)<1e-10]
    for v,c in sorted({(r['velocity_scale'],r['clock_scale']) for r in rows}):
        rr=sorted([r for r in rows if abs(r['velocity_scale']-v)<1e-12 and abs(r['clock_scale']-c)<1e-12],key=lambda r:r['xi'])
        ax.plot([r['xi'] for r in rr],[r['best_jacobi_rate'] for r in rr],marker='.',label=f'wV={v:g}, wTheta={c:g}')
    ax.set(xlabel='physical xi',ylabel='minimal rate among sampled initial planes',
        title='Q550 v18.54e | Declared metric-scale sensitivity')
    ax.legend(fontsize=8);fig.tight_layout();fig.savefig(out/'physical_window_metric_sensitivity.png',dpi=160);plt.close(fig)
