#!/usr/bin/env python3
"""Q550 v18.54l: frozen clock remote recurrence and posture diagnostics (English only)."""
from pathlib import Path
from contextlib import ExitStack
import argparse,csv,json
import numpy as np
from parent_i import ROOT,CFG,load_parent
from trajectory_j import PhysicalData
from clock_j import anchor_tensor,one_clock
from geometry_i_verified import E
OUT=ROOT/'results'
def readcsv(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def savecsv(p,rows):
 if not rows:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)));w.writeheader();w.writerows(rows)
def norm(x):return float(np.linalg.norm(x))
def cosine(a,b):
 na=norm(a);nb=norm(b)
 return float(np.dot(a,b)/(na*nb)) if min(na,nb)>1e-12 else None
def freeze(model):
 t=float(CFG['anchor_xi']);key=CFG['anchor_case'];cent=[]
 for ti in np.linspace(t-.2,t+.2,9):
  st=model.get(key,float(ti));cent.append((st['q'].copy(),anchor_tensor(st)))
 fit=next(r for r in readcsv(ROOT/'inputs/physical_anchor_stitched_clock_fit_and_holdout.csv') if int(r['n_centers'])==9 and abs(float(r['width'])-.12)<1e-12)
 rows=[r for r in readcsv(ROOT/'inputs/physical_anchor_stitched_clock_samples.csv') if int(r['n_centers'])==9 and abs(float(r['width'])-.12)<1e-12]
 assert rows
 w=np.asarray(json.loads(rows[0]['weights_json']),float)*float(fit['clock_scale'])
 for row in rows:
  other=np.asarray(json.loads(row['weights_json']),float)*float(row['clock_scale'])
  if np.max(np.abs(other-w))>1e-12:raise RuntimeError('NONCONSTANT_PARENT_WEIGHTS')
 return cent,w

def parts(st,cent,w):
 a=np.zeros(5);H=np.zeros((5,5))
 for (qc,hc),ww in zip(cent,w):
  _,aa,hh=one_clock(st['q'],qc,hc,.12)
  a+=ww*aa;H+=ww*hh
 b=(E@st['A']@st['L']).ravel()
 g=(a[None,:]@st['DQ']@st['L']).ravel();h=st['u']@H
 c=g+h;tot=b+c
 bn=norm(b);cn=norm(c)
 return dict(b=b,g=g,h=h,c=c,tot=tot,a=a,H=H,bnorm=bn,cnorm=cn,ratio=norm(tot)/bn if bn>1e-10 else float('nan'),rate=float(st['s']+a@st['u']))
def summary(st,p,anchor=None):
 r={'case':st['case'],'xi':st['xi'],'ratio':p['ratio'],'baseline_norm':p['bnorm'],'correction_norm':p['cnorm'],'corrected_norm':norm(p['tot']),
 'gradient_term_norm':norm(p['g']),'hessian_term_norm':norm(p['h']),'gradient_hessian_cos':cosine(p['g'],p['h']),
 'base_correction_cos':cosine(p['b'],p['c']),'clock_rate':p['rate'],'q_speed':norm(st['u']),'clock_speed':st['s'],
 'clock_gradient_norm':norm(p['a']),'clock_hessian_norm':float(np.linalg.norm(p['H'],2))}
 if anchor:
  s0,p0=anchor
  r.update(q_distance=norm(st['q']-s0['q']),full_state_distance=norm(st['z']-s0['z']),
   velocity_cos=cosine(st['u'],s0['u']),velocity_relative_difference=norm(st['u']-s0['u'])/max(norm(s0['u']),1e-12),
   baseline_source_cos=cosine(p['b'],p0['b']),gradient_jacobian_source_cos=cosine(p['g'],p0['g']),
   hessian_source_cos=cosine(p['h'],p0['h']),clock_hessian_relative_difference=norm(p['H']-p0['H'])/max(norm(p0['H']),1e-12))
 return r

def hybrid(anchor,remote):
 sa,pa=anchor;sr,pr=remote
 # Fixed geometric clock derivatives at REMOTE q; substitute only u or DQ@L at anchor, algebraically.
 Hr=pr['H'];ar=pr['a'];b=pr['b'];g=pr['g'];h=pr['h']
 u_a=sa['u'];G_a=sa['DQ']@sa['L'];G_r=sr['DQ']@sr['L']
 trials={'actual_remote':g+h,'anchor_u_at_remote_geometry':g+u_a@Hr,
 'anchor_DQL_at_remote_geometry':(ar[None,:]@G_a).ravel()+h,
 'anchor_u_and_DQL_at_remote_geometry':(ar[None,:]@G_a).ravel()+u_a@Hr,
 'anchor_baseline_with_remote_correction':pa['b']+g+h}
 out={}
 for key,c in trials.items():
  vec=c if key!='anchor_baseline_with_remote_correction' else c-pr['b']
  baseline=pa['b'] if key=='anchor_baseline_with_remote_correction' else b
  out[key+'_ratio']=norm(baseline+vec)/max(norm(baseline),1e-12)
 return out

def run(smoke):
 with ExitStack() as stack:
  p=load_parent(stack)
  m=PhysicalData(p,CFG['xi_start'],CFG['xi_end'])
  centers,w=freeze(m);key=CFG['anchor_case'];t0=float(CFG['anchor_xi'])
  anchor_state=m.get(key,t0);anchor=(anchor_state,parts(anchor_state,centers,w))
  # Parent-k remote component was found only on a coarse grid; never presume exact endpoint.
  krows=readcsv(ROOT/'inputs/parent_k_frozen_clock_out_of_window_samples.csv')
  krows=[r for r in krows if r['case']==key and r['clock']=='stitched_9_w0p12' and 21.7<=float(r['xi'])<=22.6]
  if not krows:raise RuntimeError('PARENT_K_REMOTE_WINDOW_MISSING')
  kbest=min(krows,key=lambda r:float(r['source_ratio']))
  kt=float(kbest['xi']); pst=m.get(key,kt);pp=parts(pst,centers,w)
  if abs(pp['ratio']-float(kbest['source_ratio']))>2e-6:raise RuntimeError('PARENT_K_REMOTE_REPLAY_MISMATCH')
  if smoke:
   print('V1854L_PREFLIGHT_PASS','parent_k_replay',abs(pp['ratio']-float(kbest['source_ratio'])),'coarse_remote_xi',kt)
   return
  refined=[];convergence=[];best_by_resolution={}
  for N in [101,301,601]:
   xs=np.linspace(21.7,22.6,N);samples=[]
   for ti in xs:
    s=m.get(key,float(ti));p=parts(s,centers,w);samples.append((s,p))
   good=[(s,p) for s,p in samples if np.isfinite(p['ratio']) and p['bnorm']>1e-8]
   if not good:raise RuntimeError('REMOTE_DENOMINATOR_FAIL')
   best=min(good,key=lambda sp:sp[1]['ratio']);best_by_resolution[N]=best
   convergence.append({'grid_points':N,'spacing':float(xs[1]-xs[0]),'min_xi':best[0]['xi'],'min_ratio':best[1]['ratio'],'baseline_norm':best[1]['bnorm'],
                       'count_le_0p1':sum(p['ratio']<=.1 for s,p in good),'count_le_0p5':sum(p['ratio']<=.5 for s,p in good)})
   if N==601:
    for s,p in samples:refined.append(summary(s,p,anchor))
  remote=best_by_resolution[601];rs,rp=remote
  # Find q-nearest versus response-minimal separately: one is not necessarily the other.
  nearest=min([(m.get(key,float(x)),None) for x in np.linspace(21.7,22.6,601)],key=lambda x:norm(x[0]['q']-anchor_state['q']))[0]
  near=(nearest,parts(nearest,centers,w))
  pairs=[]
  for tag,pair in [('anchor',anchor),('remote_ratio_min',remote),('remote_q_nearest',near),('parent_k_coarse_min',(pst,pp))]:
   s,p=pair;row={'marker':tag,**summary(s,p,anchor)}
   if tag!='anchor':row.update(hybrid(anchor,pair))
   pairs.append(row)
  other=[]
  for case in sorted(m.cases):
   for tag,t in [('anchor',t0),('remote_ratio_min',rs['xi']),('remote_q_nearest',near[0]['xi'])]:
    st=m.get(case,t);pr=parts(st,centers,w);other.append({'marker':tag,**summary(st,pr,anchor)})
  # Diagnostic comparison anchored in same 5D q with genuinely different u, not a trajectory claim.
  report={'version':'v18.54l','decision':'REMOTE_EQUAL_LOCUS_UNEQUAL_POSTURE_DIAGNOSTIC_ONLY','n_new_ivps':0,'n_refits':0,
    'anchor_case':key,'anchor_xi':t0,'parent_k_coarse_remote_xi':kt,'parent_k_replay_abs_difference':abs(pp['ratio']-float(kbest['source_ratio'])),
    'frozen_center_count':len(centers),'frozen_width':.12,'refinement':convergence,
    'remote_best':pairs[1],'remote_q_nearest':pairs[2],
    'counterfactual_scope':'Algebraically swap u and DQ@L at frozen remote geometry; not a physically realizable orbit or causal intervention.',
    'interpretation_limits':['5D q-nearness alone does not imply 11D state/velocity equality.','The 11D coordinates are representation-dependent and their Euclidean norm is not a model-natural metric.','Only interpolation of inherited authenticated traces; grid refinement is not integration-error refinement.','Pointwise source cancellation does not prove resonant transport or a globally selected material clock.']}
  OUT.mkdir(exist_ok=True)
  savecsv(OUT/'refined_remote_profile.csv',refined);savecsv(OUT/'diagnostic_pairs.csv',pairs);savecsv(OUT/'cross_case_remote.csv',other)
  (OUT/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
  lines=['# Q550 v18.54l — Remote Cancellation Recurrence & Equal-Locus Unequal-Posture Discrimination','',
   '**Classification:** numerical diagnostic only; no new IVP, no refit, no proof of physical recurrence.','',
   f"Anchor xi = {t0:.6f}; remote minimum xi = {rs['xi']:.9f}; ratio = {rp['ratio']:.9g}; baseline = {rp['bnorm']:.9g}.",
   f"5D q distance = {norm(rs['q']-anchor_state['q']):.9g}; 11D state distance = {norm(rs['z']-anchor_state['z']):.9g}; velocity cosine = {cosine(rs['u'],anchor_state['u'])}.",'',
   '| Grid | Min xi | Min ratio | Baseline norm |','|---:|---:|---:|---:|']
  for v in convergence:lines.append(f"| {v['grid_points']} | {v['min_xi']:.9f} | {v['min_ratio']:.6g} | {v['baseline_norm']:.6g} |")
  lines+=['','## Counterfactual posture swaps','', 'All swaps are *algebraic* controls, not physical trajectories.','']
  for k,v in hybrid(anchor,remote).items():lines.append(f'- {k}: {v:.9g}')
  lines+=['','## Scope limitations','']+['- '+x for x in report['interpretation_limits']]
  (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text('\n'.join(lines)+'\n')
  import matplotlib;matplotlib.use('Agg')
  import matplotlib.pyplot as plt
  fig,ax=plt.subplots(figsize=(10,5));ax.plot([r['xi'] for r in refined],[r['ratio'] for r in refined]);ax.axhline(.1,ls=':',c='gray');ax.axhline(1.,ls='--',c='gray');ax.axvline(kt,ls=':',label='parent-k coarse minimum');ax.axvline(rs['xi'],ls='-',label='refined minimum');ax.set(xlabel='physical xi',ylabel='corrected / baseline source norm',title='v18.54l: remote cancellation (frozen clock)');ax.legend();fig.tight_layout();fig.savefig(OUT/'remote_cancellation_refinement.png',dpi=160);plt.close(fig)
  fig,ax=plt.subplots(figsize=(10,5));ax.plot([r['xi'] for r in refined],[r['q_distance'] for r in refined],label='5D q distance');ax.plot([r['xi'] for r in refined],[r['velocity_relative_difference'] for r in refined],label='relative q-velocity difference');ax.set(xlabel='physical xi',ylabel='distance / relative velocity',title='v18.54l: locus and posture separation');ax.legend();fig.tight_layout();fig.savefig(OUT/'remote_locus_posture_separation.png',dpi=160);plt.close(fig)
  print('V1854L_AUDIT_COMPLETE','remote_min_xi',rs['xi'],'min_ratio',rp['ratio'],'q_distance',norm(rs['q']-anchor_state['q']),flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--smoke',action='store_true');a=parser.parse_args();run(a.smoke)
