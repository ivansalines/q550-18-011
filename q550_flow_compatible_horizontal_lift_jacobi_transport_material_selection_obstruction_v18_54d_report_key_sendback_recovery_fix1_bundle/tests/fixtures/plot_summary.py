#!/usr/bin/env python3
"""Source-contained plotting: no arbitrary fitted lines or visual claims."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

NAMES=['cartesian','generalized','sasaki','semispray','energy_shell','energy_shell_eta_0.5']

def make_plots(summary,finite,folder):
    folder=Path(folder)
    for tag in sorted(set(r['case'] for r in summary)):
        fig,ax=plt.subplots(figsize=(10,5.5))
        arr=[r for r in finite if r['case']==tag]
        for lift in NAMES:
            by_h=sorted([(r['h'],r['jacobi_vertical_normalized']) for r in arr if r['lift']==lift])
            hset=sorted(set(x for x,y in by_h))
            values=[np.mean([y for x,y in by_h if x==h]) for h in hset]
            ax.plot(hset,values,'o-',label=lift,markersize=3)
        ax.set(xlabel='Horizon h in xi',ylabel='Mean relative Jacobi vertical defect',
               title='Q550 v18.54d — '+tag.replace('__',' / '))
        ax.grid(alpha=.25);ax.legend(fontsize=8)
        fig.tight_layout();fig.savefig(folder/('flow_jacobi_obstruction_'+tag+'.png'),dpi=140)
        plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5.5))
    for lift in NAMES:
        vals=[r['mean_C_model'] for r in summary if r['lift']==lift]
        ax.scatter([lift]*len(vals),vals,alpha=.75)
    ax.set_ylabel('Model-flow local vertical generator Frobenius norm')
    ax.set_title('Six authenticated Q550 trajectories')
    ax.tick_params(axis='x',labelrotation=30)
    ax.grid(axis='y',alpha=.25);fig.tight_layout()
    fig.savefig(folder/'flow_local_generator_by_lift.png',dpi=140)
    plt.close(fig)
