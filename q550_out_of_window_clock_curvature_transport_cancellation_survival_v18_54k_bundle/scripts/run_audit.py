#!/usr/bin/env python3
"""v18.54k frozen clock transport: inherited, authenticated physical interpolations only."""
from pathlib import Path
from contextlib import ExitStack
import argparse,csv,json,math
import numpy as np
from parent_i import ROOT,CFG,load_parent
from trajectory_j import PhysicalData
from clock_j import anchor_tensor,one_clock
from geometry_i_verified import E

OUT=ROOT/'results'

def readcsv(path):
 with path.open(newline='') as f:return list(csv.DictReader(f))
def savecsv(path,rows):
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def metrics(st,centers,width,weights):
 base=np.asarray(E@st['A']@st['L']).ravel()
 db=np.zeros_like(base); rate=float(st['s']); gn=0.;hn=0.
 for (q,H),weight in zip(centers,weights):
  _,a,h=one_clock(st['q'],q,H,width)
  db+=weight*((a[None,:]@st['DQ']@st['L']).ravel()+st['u']@h)
  rate+=weight*float(a@st['u'])
  gn+=abs(weight)*float(np.linalg.norm(a));hn+=abs(weight)*float(np.linalg.norm(h,2))
 denom=float(np.linalg.norm(base))
 return dict(source_ratio=float(np.linalg.norm(base+db)/denom) if denom>1e-12 else None,
   baseline_norm=denom,corrected_norm=float(np.linalg.norm(base+db)),clock_rate=rate,
   grad_upper=gn,hessian_upper=hn)
def freeze(model):
 t0=float(CFG['anchor_xi']);case=CFG['anchor_case'];st0=model.get(case,t0)
 h0=anchor_tensor(st0)
 single=[(st0['q'].copy(),h0.copy())]
 n=9; half=float(CFG['stitched_support_halfspan_xi'])
 points=np.linspace(t0-half,t0+half,n)
 centers=[]
 for t in points:
  st=model.get(case,float(t));centers.append((st['q'].copy(),anchor_tensor(st)))
 fits=readcsv(ROOT/'inputs/physical_anchor_stitched_clock_fit_and_holdout.csv')
 fit=next(x for x in fits if int(x['n_centers'])==9 and abs(float(x['width'])-.12)<1e-12)
 samples=readcsv(ROOT/'inputs/physical_anchor_stitched_clock_samples.csv')
 rows=[x for x in samples if int(x['n_centers'])==9 and abs(float(x['width'])-.12)<1e-12]
 if not rows:raise RuntimeError('PARENT_J_FROZEN_WEIGHTS_MISSING')
 weights=np.asarray(json.loads(rows[0]['weights_json']),float)*float(fit['clock_scale'])
 for row in rows:
  if not np.allclose(np.asarray(json.loads(row['weights_json']),float)*float(row['clock_scale']),weights,rtol=0,atol=1e-13):
   raise RuntimeError('PARENT_J_WEIGHTS_NOT_CONSTANT')
 # Exact replay on original parent-j sampling, no coefficient optimization.
 test=[]
 for row in rows[::max(1,len(rows)//11)]:
  st=model.get(case,float(row['xi']));p=metrics(st,centers,.12,weights)
  if abs(p['source_ratio']-float(row['ratio']))>2e-6 or abs(p['clock_rate']-float(row['clock_rate']))>2e-6:
   raise RuntimeError('PARENT_J_FROZEN_FIT_REPLAY_FAIL')
  test.append(abs(p['source_ratio']-float(row['ratio'])))
 return dict(single=single,stitched=centers,weights=weights,replay_max_error=max(test),fit=fit)

def chunks_over(x,ok):
 result=[];first=None
 for i,flag in enumerate(ok):
  if flag and first is None:first=i
  if first is not None and (not flag or i==len(ok)-1):
   last=i if flag and i==len(ok)-1 else i-1
   result.append(dict(xi_left=float(x[first]),xi_right=float(x[last]),n_points=last-first+1,
                      left_censored=first==0,right_censored=last==len(x)-1))
   first=None
 return result

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--smoke',action='store_true');a=parser.parse_args()
 with ExitStack() as stack:
  parent=load_parent(stack)
  model=PhysicalData(parent,CFG['xi_start'],CFG['xi_end'])
  frozen=freeze(model)
  t0=float(CFG['anchor_xi']);cases=sorted(model.cases)
  # Out-of-fit sweep, with dense near-anchor and wider segments; no extrapolation outside
  # authenticated input support, no newly integrated physical/variational trajectories.
  x=np.unique(np.concatenate((np.linspace(CFG['xi_start'],CFG['xi_end'],31 if a.smoke else 151),
           np.linspace(t0-.5,t0+.5,31 if a.smoke else 201),
           np.linspace(t0-.21,t0+.21,21 if a.smoke else 85),np.array([t0]))))
  x=x[(x>=CFG['xi_start'])&(x<=CFG['xi_end'])]
  if a.smoke:cases=[CFG['anchor_case']]
  rows=[];summaries=[]
  for case in cases:
   for xi in x:
    st=model.get(case,float(xi));distance=float(np.linalg.norm(st['q']-frozen['single'][0][0]))
    specs=[('single_w0p2',frozen['single'],.2,np.array([1.])),
           ('stitched_9_w0p12',frozen['stitched'],.12,frozen['weights'])]
    for label,cc,w,weights in specs:
     m=metrics(st,cc,w,weights)
     rows.append(dict(case=case,xi=float(xi),delta_xi=float(xi-t0),abs_delta_xi=abs(float(xi-t0)),
        q_distance_to_anchor=distance,clock=label,inside_fit_window=abs(xi-t0)<=.2+1e-10,
        **m))
   print('V1854K_CASE',case,'n_xi',len(x),flush=True)
  for case in cases:
   for label in ('single_w0p2','stitched_9_w0p12'):
    rs=sorted((r for r in rows if r['case']==case and r['clock']==label),key=lambda r:r['xi'])
    ts=np.array([r['xi'] for r in rs]);rat=np.array([r['source_ratio'] if r['source_ratio'] is not None else np.inf for r in rs]);rates=np.array([r['clock_rate'] for r in rs])
    for bound in (.1,.5,1.):
     segs=chunks_over(ts,rat<=bound)
     for j,s in enumerate(segs):summaries.append(dict(case=case,clock=label,threshold=bound,component=j,
        contains_anchor=bool(s['xi_left']<=t0<=s['xi_right']),**s))
    if not np.all(np.isfinite(rates)):raise RuntimeError('NONFINITE_CLOCK_RATE')
  report={'version':'v18.54k','decision':'FROZEN_OUT_OF_WINDOW_TRANSPORT_DIAGNOSTIC_ONLY',
    'parent_j_fit':'9 centers w=0.12 coefficients reproduced exactly, no refitting',
    'parent_replay_max_ratio_error':frozen['replay_max_error'],'n_cases':len(cases),
    'n_xi_per_case':len(x),'n_rows':len(rows),'n_new_ivps':0,'n_reoptimized_weights':0,
    'xi_domain':[float(CFG['xi_start']),float(CFG['xi_end'])],
    'fit_window':[t0-.2,t0+.2],
    'by_case':{},'scope_limitations':[
      'Physical trajectories and variational objects are reconstructed from authenticated ancestry through CubicSpline interpolations, not new IVPs.',
      'Out-of-window is a prediction within inherited xi support, not an extrapolation to unobserved dynamical time.',
      'Curve shape and component endpoints are finite-grid observations, not continuous interval certificates.',
      'The frozen stitched fit was optimized on one case only. Cross-case transfer is not a shared physical clock proof.',
      'Ratio below 1 is improvement, not complete cancellation. A source ratio below 0.1 is at least 90 percent relative norm reduction.',
      'Positive clock rate at sampled xi points is not a global monotonicity theorem.',
      'No material constitutive clock, unique selection, or global nonexistence is certified.'
    ]}
  for case in cases:
   report['by_case'][case]={}
   for label in ('single_w0p2','stitched_9_w0p12'):
    rr=[r for r in rows if r['case']==case and r['clock']==label]
    outside=[r for r in rr if not r['inside_fit_window']]
    for r in rr:
     if r['source_ratio'] is None:raise RuntimeError('BASELINE_SOURCE_TOO_SMALL')
    report['by_case'][case][label]={
      'min_clock_rate_sampled':min(r['clock_rate'] for r in rr),
      'outside_fit_rms_ratio':float(np.sqrt(np.mean([r['source_ratio']**2 for r in outside]))),
      'outside_fit_max_ratio':max(r['source_ratio'] for r in outside),
      'outside_fit_fraction_improved':float(np.mean([r['source_ratio']<1 for r in outside])),
      'outside_fit_fraction_le_0p1':float(np.mean([r['source_ratio']<=.1 for r in outside])),
      'last_sampled_ratio':rr[-1]['source_ratio'],
      'min_baseline_norm':min(r['baseline_norm'] for r in rr)}
  if a.smoke:
   print('V1854K_SMOKE_PASS',report['n_rows'],'replay',frozen['replay_max_error']);return
  OUT.mkdir(exist_ok=True)
  savecsv(OUT/'frozen_clock_out_of_window_samples.csv',rows)
  if summaries:savecsv(OUT/'cancellation_connected_components.csv',summaries)
  (OUT/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
  import matplotlib;matplotlib.use('Agg')
  import matplotlib.pyplot as plt
  fig,ax=plt.subplots(figsize=(11,5.8))
  for label in ('single_w0p2','stitched_9_w0p12'):
   v=[r for r in rows if r['case']==CFG['anchor_case'] and r['clock']==label]
   ax.plot([r['xi'] for r in v],[r['source_ratio'] for r in v],label=label,lw=1.5)
  ax.axvspan(t0-.2,t0+.2,alpha=.12,label='parent-j fit window');ax.axhline(.1,ls=':',lw=1)
  ax.axhline(1.,ls='--',lw=1);ax.set(xlabel='Physical xi (authenticated interpolation)',ylabel='corrected / baseline source norm',title='Q550 v18.54k — frozen clock out-of-window survival')
  ax.set_yscale('symlog',linthresh=.1);ax.legend();fig.tight_layout();fig.savefig(OUT/'frozen_clock_out_of_window_survival.png',dpi=170);plt.close(fig)
  lines=['# Q550 v18.54k — Frozen Clock-Curvature Out-of-Window Survival','',
   '**Classification:** frozen-clock numerical diagnostic only; no material-clock certificate.','',
   'Parent-j nine-center w=.12 weights are replayed exactly and held fixed throughout all cases.','',
   f"Total samples: {len(rows)}; cases: {len(cases)}; xi range: {CFG['xi_start']}–{CFG['xi_end']}.",'',
   '| Case | Clock | Outside-fit RMS ratio | Fraction improved | Minimum sampled clock rate |',
   '|---|---|---:|---:|---:|']
  for case in cases:
   for name,v in report['by_case'][case].items():
    lines.append(f"| {case} | {name} | {v['outside_fit_rms_ratio']:.6g} | {v['outside_fit_fraction_improved']:.4f} | {v['min_clock_rate_sampled']:.6g} |")
  lines.extend(['','## Limitations','']+['- '+s for s in report['scope_limitations']])
  (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text('\n'.join(lines)+'\n')
  print('V1854K_AUDIT_COMPLETE',len(rows),'rows',flush=True)
if __name__=='__main__':main()
