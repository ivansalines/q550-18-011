#!/usr/bin/env python3
"""Q550 v18.54j: physical-trajectory curvature localization and bounded selection.
Counterfactual exact scalar clocks f(q): no new nonlinear or Jacobi IVPs.
No claim of global nonexistence or material time uniqueness.
"""
from __future__ import annotations
import csv,json,math,argparse,collections
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy.integrate import trapezoid
from parent_i import ROOT,CFG,load_parent
from trajectory_j import PhysicalData
from clock_curvature_i import gaussian_curvature_bump
from clock_j import anchor_tensor,one_clock,sum_clock
from geometry_i_verified import E,evaluate
OUT=ROOT/'results'

def native(o):
 if isinstance(o,np.generic):return native(o.item())
 if isinstance(o,np.ndarray):return native(o.tolist())
 if isinstance(o,dict):return {str(k):native(v) for k,v in o.items()}
 if isinstance(o,(list,tuple)):return [native(z) for z in o]
 if isinstance(o,float) and not math.isfinite(o):raise RuntimeError('NONFINITE_REPORT')
 return o

def write_csv(name,rs):
 if not rs:raise RuntimeError('EMPTY_CSV '+name)
 with (OUT/name).open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]),extrasaction='raise');w.writeheader();w.writerows(rs)

def base_vector(st):return (E@st['A']@st['L']).ravel()

def source_delta(st,a,H):
 return (a.reshape(1,5)@st['DQ']@st['L']).ravel()+st['u']@H

def clock_result(st,a,H):
 b=base_vector(st);delta=source_delta(st,a,H);return b+delta,float(st['s']+a@st['u'])

def at_case_nodes(parent,case):
 times=sorted({round(float(r['xi']),10) for r in parent['r1_nodes'] if r['case']==case})
 if len(times)!=18:raise RuntimeError('PARENT_NODES_INVALID '+case)
 return times

def get_near_anchor_width(t,residuals,threshold):
 """Connected near-zero span containing anchor t0; report 0 if anchor fails."""
 mid=int(np.argmin(np.abs(t-CFG['anchor_xi'])))
 good=np.asarray(residuals)<=threshold
 if not good[mid]:return 0.,0.,0.,False
 a=mid;b=mid
 while a>0 and good[a-1]:a-=1
 while b<len(t)-1 and good[b+1]:b+=1
 return float(t[b]-t[a]),float(t[mid]-t[a]),float(t[b]-t[mid]),bool(a==0 or b==len(t)-1)

def run(smoke=False):
 with ExitStack() as stack:
  p=load_parent(stack)
  model=PhysicalData(p,CFG['xi_start'],CFG['xi_end'])
  case=CFG['anchor_case'];t0=float(CFG['anchor_xi']);anchor=model.get(case,t0)
  H0=anchor_tensor(anchor)
  if abs(float(np.linalg.norm(H0))-float(p['i_report']['anchor_curvature_H_fro']))>1e-9:raise RuntimeError('PARENT_I_ANCHOR_HESSIAN_REPLAY')
  aa=one_clock(anchor['q'],anchor['q'],H0,0.05)
  source0,_=clock_result(anchor,aa[1],aa[2])
  if np.linalg.norm(source0)>1e-10:raise RuntimeError('LOCAL_ANCHOR_CANCELLATION_REPLAY')
  denseN=13 if smoke else CFG['anchor_samples']
  span=.05 if smoke else CFG['anchor_half_window_xi']
  times=np.linspace(t0-span,t0+span,denseN)
  dense=[model.get(case,t) for t in times]
  widths=CFG['bump_widths'][:2] if smoke else CFG['bump_widths']
  single=[];summary=[];max_adapt=0.
  base=np.array([base_vector(z) for z in dense]);base_norm=np.linalg.norm(base,axis=1)
  for width in widths:
   ratios=[];clock_rates=[];gradnorm=[];hnorm=[];rows=[]
   for i,st in enumerate(dense):
    val,a,H=one_clock(st['q'],anchor['q'],H0,width)
    fsource,rate=clock_result(st,a,H);sn=float(np.linalg.norm(fsource));ratio=sn/float(base_norm[i]);ratios.append(ratio);clock_rates.append(rate)
    gradnorm.append(float(np.linalg.norm(a)));hnorm.append(float(np.linalg.norm(H,ord=2)))
    if i==denseN//2:
     info=evaluate(st['A'],st['J'],st['DQ'],st['L'],st['N'],st['u'],st['s'],a,H)
     max_adapt=max(max_adapt,info['covariance_defect'])
     if info['covariance_defect']>1e-8:raise RuntimeError('ADAPTED_CLOCK_GAUGE')
    rows.append(dict(case=case,xi=st['xi'],width=width,q_distance_to_anchor=float(np.linalg.norm(st['q']-anchor['q'])),
      baseline_source_norm=base_norm[i],clock_source_norm=sn,source_ratio=ratio,clock_rate=rate,
      grad_norm=gradnorm[-1],hessian_operator_norm=hnorm[-1],domain='physical_interpolated_anchor_arc'))
   single+=rows
   near10=get_near_anchor_width(times,ratios,0.1);near50=get_near_anchor_width(times,ratios,0.5)
   summary.append(dict(width=width,n_samples=denseN,minimum_rate=min(clock_rates),min_source_ratio=min(ratios),
    anchor_ratio=ratios[denseN//2],connected_width_ratio_le_0p1_xi=near10[0],connected_width_ratio_le_0p5_xi=near50[0],
    half_left_0p1=near10[1],half_right_0p1=near10[2],window_edge_censored_0p1=near10[3],
    min_grad=min(gradnorm),max_grad=max(gradnorm),max_hessian_operator_norm=max(hnorm),
    total_integrated_relative_improvement=float(trapezoid(np.maximum(0,1-np.array(ratios)),times)),
    anchor_q_speed=float(np.linalg.norm(anchor['u'])),analytic_gradient_global_upper_bound=2*float(np.linalg.norm(H0,ord=2))*width))
  print('V1854J_ANCHOR_SCAN_PASS',len(single),len(summary),flush=True)
  if smoke:
   if len(single)!=26 or min(s['minimum_rate'] for s in summary)<=0:raise RuntimeError('SMOKE_ANCHOR_FAIL')
   print('V1854J_AUTHENTIC_SMOKE_PASS',len(single),'local observations',flush=True)
   return
  # Localized clock transfer to all historical cases: use both 18 original nodes
  # and a higher-resolution neighborhood of the anchor shared with those cases.
  transfer=[]
  tw=np.linspace(t0-.45,t0+.45,CFG['transfer_samples_per_case'])
  for c in sorted(model.cases):
   pts=sorted({round(float(t),11) for t in list(tw)+at_case_nodes(p,c) if CFG['xi_start']<=t<=CFG['xi_end']})
   for t in pts:
    st=model.get(c,t)
    for width in widths:
     _,a,H=one_clock(st['q'],anchor['q'],H0,width)
     fsource,rate=clock_result(st,a,H);b=float(np.linalg.norm(base_vector(st)))
     transfer.append(dict(case=c,xi=t,width=width,q_distance_to_anchor=float(np.linalg.norm(st['q']-anchor['q'])),
       ratio=float(np.linalg.norm(fsource))/b,clock_rate=rate,grad_norm=float(np.linalg.norm(a)),
       hessian_operator_norm=float(np.linalg.norm(H,2)),is_anchor_case=c==case,
       observation='authenticated_physical_trajectory_interpolated_no_new_ivps'))
   print('V1854J_TRANSFER_CASE',c,'nodes',len(pts),flush=True)
  # Stitched clocks: construct many exact scalar Gaussian bumps centered at physical
  # trajectory points, solve a constrained family of training-only least squares,
  # compare on held-out points. This is NOT a global nonexistence certificate.
  selected=[(st,base_vector(st)) for st in dense if abs(st['xi']-t0)<=CFG['stitched_support_halfspan_xi']+1e-9]
  stitched=[];fits=[]
  ti=np.array([st['xi'] for st,_ in selected]);B0=np.stack([b for _,b in selected])
  index=np.arange(len(selected));train=(index%8==0);hold=~train
  for n in CFG['stitched_centers_count']:
   ctimes=([t0] if n==1 else np.linspace(t0-CFG['stitched_support_halfspan_xi'],t0+CFG['stitched_support_halfspan_xi'],n))
   centers=[]
   for tt in ctimes:
    loc=model.get(case,tt);centers.append(dict(q=loc['q'],H=anchor_tensor(loc)))
   for width in CFG['stitched_widths']:
    B=np.empty((len(selected),5,n));dr=np.empty((len(selected),n));gg=np.empty((len(selected),n));hh=np.empty((len(selected),n))
    for i,(st,_) in enumerate(selected):
     for j,center in enumerate(centers):
      _,a,H=one_clock(st['q'],center['q'],center['H'],width)
      B[i,:,j]=source_delta(st,a,H)
      dr[i,j]=float(a@st['u']);gg[i,j]=np.linalg.norm(a);hh[i,j]=np.linalg.norm(H,2)
    # Ridge only stabilizes the finite-dimensional fit; its value is declared.
    xx=B[train].reshape(-1,n);yy=-B0[train].reshape(-1)
    lam=1e-8*max(1.,np.linalg.norm(xx,ord='fro')**2)/n
    weights=np.linalg.solve(xx.T@xx+lam*np.eye(n),xx.T@yy)
    # Scale along ray to keep a positive sampled clock-rate margin (not a globally certified constraint).
    orig_s=np.array([st['s'] for st,_ in selected]);pert=dr@weights
    allowed=0.5*float(np.min(orig_s))
    negative=pert < 0
    frac=min(1.,float(np.min((orig_s[negative]-allowed)/(-pert[negative]))) if np.any(negative) else 1.)
    frac=max(0.,frac);wused=weights*frac
    residual=B0+np.einsum('ivj,j->iv',B,wused)
    src=np.linalg.norm(residual,axis=1);ratio=src/np.linalg.norm(B0,axis=1)
    speed=orig_s+dr@wused
    gn=np.sum(np.abs(gg*wused[None,:]),axis=1)
    hn=np.sum(np.abs(hh*wused[None,:]),axis=1) # provable triangle upper bound
    for i,(st,_) in enumerate(selected):
     stitched.append(dict(n_centers=n,width=width,xi=st['xi'],training=bool(train[i]),
       ratio=float(ratio[i]),clock_source_norm=float(src[i]),clock_rate=float(speed[i]),
       gradient_norm_upper_bound=float(gn[i]),hessian_operator_norm_upper_bound=float(hn[i]),
       clock_scale=frac,weights_json=json.dumps(weights.tolist()),domain='single_anchor_case_counterfactual'))
    fits.append(dict(n_centers=n,width=width,n_train=int(np.sum(train)),n_holdout=int(np.sum(hold)),
      clock_scale=frac,unscaled_weight_l2=float(np.linalg.norm(weights)),scaled_weight_l2=float(np.linalg.norm(wused)),
      train_rms_ratio=float(np.sqrt(np.mean(ratio[train]**2))),holdout_rms_ratio=float(np.sqrt(np.mean(ratio[hold]**2))),
      max_holdout_ratio=float(np.max(ratio[hold])),min_clock_rate=float(np.min(speed)),max_grad_upper_bound=float(np.max(gn)),
      max_hessian_upper_bound=float(np.max(hn)),ridge_lambda=lam,source_norm_at_anchor=float(src[np.argmin(abs(ti-t0))]),
      domain='finite_family_least_squares_heldout_not_global_certificate'))
  # Synthetic and independent derivative checks away from the bump center
  check=[]
  for wid in [0.008,0.05,0.20]:
   for shift in [0,0.25,0.8]:
    q=anchor['q']+wid*shift*anchor['u']/np.linalg.norm(anchor['u'])
    _,a,H=one_clock(q,anchor['q'],H0,wid)
    step=max(1e-7,min(1e-5,wid*1e-3))
    gnum=np.zeros(5);Hnum=np.zeros((5,5))
    for k in range(5):
     e=np.eye(5)[k];fp,gp,_=one_clock(q+step*e,anchor['q'],H0,wid);fm,gm,_=one_clock(q-step*e,anchor['q'],H0,wid)
     gnum[k]=(fp-fm)/(2*step);Hnum[:,k]=(gp-gm)/(2*step)
    check.append(dict(width=wid,normalized_offset=shift,step=step,
      independent_grad_error=float(np.linalg.norm(gnum-a)),independent_hessian_error=float(np.linalg.norm(Hnum-H)),
      symmetric_hessian_defect=float(np.linalg.norm(H-H.T))))
  if max(x['independent_hessian_error'] for x in check)>1e-5:raise RuntimeError('INDEPENDENT_HESSIAN_TEST_FAILED')
  if abs(min(x['source_ratio'] for x in single if x['xi']==t0))>1e-8:raise RuntimeError('ANCHOR_SOURCE_NOT_CANCELLED')
  OUT.mkdir(exist_ok=True)
  for name,rows in [('physical_anchor_dense_curvature_persistence.csv',single),
       ('physical_anchor_localized_width_summary.csv',summary),
       ('physical_window_six_case_transfer.csv',transfer),
       ('physical_anchor_stitched_clock_fit_and_holdout.csv',fits),
       ('physical_anchor_stitched_clock_samples.csv',stitched),
       ('independent_bump_gradient_hessian_fd.csv',check)]:write_csv(name,rows)
  n_nonmono=sum(x['clock_rate']<=0 for x in transfer)
  report=dict(version='Q550-v18.54j',decision='LOCAL_CURVATURE_CANCELLATION_TRAJECTORY_PERSISTENCE_AND_STITCHING_FAMILY_DIAGNOSTIC__NO_GLOBAL_MATERIAL_CLOCK_SELECTION_CERTIFICATE',
    parent_i_zip_sha256=CFG['parent_i_sha256'],parent_ancestor=p['ancestor'],
    anchor_case=case,anchor_xi=t0,anchor_q=anchor['q'],anchor_q_speed=float(np.linalg.norm(anchor['u'])),
    anchor_H_fro=float(np.linalg.norm(H0)),max_anchor_adapted_covariance_defect=max_adapt,
    n_anchor_dense_samples=denseN,n_dense_single_rows=len(single),n_width_summary=len(summary),
    n_six_case_transfer_rows=len(transfer),n_stitched_sample_rows=len(stitched),n_stitched_fits=len(fits),
    n_independent_fd_checks=len(check),n_new_nonlinear_ivps=0,n_new_linear_jacobi_ivps=0,
    min_single_bump_clock_rate=min(x['clock_rate'] for x in single),
    n_nonmonotone_transfer_samples=n_nonmono,
    min_stitched_clock_rate=min(x['min_clock_rate'] for x in fits),
    max_independent_hessian_fd_error=max(x['independent_hessian_error'] for x in check),
    widths=widths, summary_by_width=summary,
    limitations=[
      'All physical states are authenticated trajectory INTERPOLATIONS and not new nonlinear integrations; between-node interval certification is not provided.',
      'The Gaussian bump is a deliberately engineered scalar-clock counterfactual canceling a local source; no physical material time law is inferred.',
      'Persistence widths use finite dense xi sampling, threshold 0.1 or 0.5 relative to the baseline source, and may be grid limited.',
      'The multi-bump ridge fit is trained and held out on one near-anchor physical trajectory segment; positivity is enforced on sampled training and holdout points by scaling.',
      'The stitched family is finite (center counts and widths declared) and cannot establish nonexistence of all smooth clocks on a trajectory or globally.',
      'Monotonicity and Hessian bounds are evaluated along sampled trajectories, not certified over the full state space.',
      'Clock gradients, Hessians, source vectors and their Euclidean norms refer to declared 5D physical-coordinate and xi conventions.',
      'No unique constitutive material clock or physical holonomy is established.'
    ])
  (OUT/'report.json').write_text(json.dumps(native(report),indent=2,allow_nan=False)+'\n')
  from plot_j import plots
  plots(single,summary,fits,OUT)
  lines=['# Q550 — v18.54j: Clock-Curvature Localization, Trajectory Persistence & Global-Selection Obstruction Audit','',
   '**Decision**: `'+report['decision']+'`','',
   '## Mechanism','',
   'The exact scalar Gaussian clock f_w(q) satisfies grad f_w(q*)=0, H_f(q*)=H*, with H* chosen to cancel the v18.54i source at q*.',
   'It is smooth for each w, but H_f(q*) does not tend to zero as w tends to zero. This is a C1-small, NOT uniformly C2-small construction.','',
   '## Physical-window sample protocol','',
   f'- {denseN} interpolated nodes around the genuine Q550 anchor {case} at xi={t0}, plus six-case transfer and 18 historical nodes per case.',
   '- No nonlinear/Jacobi IVPs are recomputed. Both the near-anchor interpolation and external phase are inherited and authenticated.','',
   '## Scientific exclusions','',
   '- Local cancellation at an anchor is not evidence of persistent cancellation along the trajectory.',
   '- A finite multi-bump least-squares fit cannot prove a global selection theorem or global nonexistence.',
   '- Successful pointwise or samplewise clock monotonicity is not an interval or full-state certificate.','',
   '## Width summary','',
   '| Gaussian width w | Connected xi width with ratio ≤0.1 | Connected xi width with ratio ≤0.5 | Min clock rate |','|---:|---:|---:|---:|']
  for row in summary:lines.append(f"| {row['width']:.5g} | {row['connected_width_ratio_le_0p1_xi']:.8g} | {row['connected_width_ratio_le_0p5_xi']:.8g} | {row['minimum_rate']:.7g} |")
  lines+=['','## Fit and holdout','', '| Centers | w | Train RMS ratio | Holdout RMS ratio | Min clock rate |','|---:|---:|---:|---:|---:|']
  for f in fits:lines.append(f"| {f['n_centers']} | {f['width']:.4g} | {f['train_rms_ratio']:.6g} | {f['holdout_rms_ratio']:.6g} | {f['min_clock_rate']:.6g} |")
  lines+=['','All tables are auditable from the included scripts and CSVs; numerical data are diagnostics, not a constitutive law.']
  (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text('\n'.join(lines)+'\n')
  print('V1854J_FULL_COMPLETE',len(single),len(transfer),len(stitched),len(fits),flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--smoke',action='store_true');ap.add_argument('--require-parent',action='store_true');args=ap.parse_args();run(smoke=args.smoke)
