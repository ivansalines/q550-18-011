#!/usr/bin/env python3
"""v18.54n: chart-covariant transport audit, no physical connection certification.

The physical q chart is Cartesian. Its Euclidean Levi-Civita connection is flat.
Polar reparameterization of the first four q coordinates has nonzero Christoffel
symbols, but its covariant parallel transport maps to identity in Cartesian q.
This is not a constitutive 11D kinetic connection, which is not identifiable
from the rank-five pullback alone.
"""
from pathlib import Path
from contextlib import ExitStack
import argparse,csv,json
import numpy as np
from parent_i import ROOT,CFG,load_parent
from trajectory_j import PhysicalData
from parent_m import freeze,evaluated,magnitude,cos
OUT=ROOT/'results'
def chart(q):
    x,y,X,Y,h=np.asarray(q,float)
    r=np.hypot(x,y); R=np.hypot(X,Y)
    if min(r,R)<1e-8:raise RuntimeError('POLAR_CHART_SINGULAR')
    th=np.arctan2(y,x); ph=np.arctan2(Y,X)
    B=np.zeros((5,5))
    B[0:2,0]=[np.cos(th),np.sin(th)]
    B[0:2,1]=[-r*np.sin(th),r*np.cos(th)]
    B[2:4,2]=[np.cos(ph),np.sin(ph)]
    B[2:4,3]=[-R*np.sin(ph),R*np.cos(ph)]
    B[4,4]=1
    g=B.T@B
    # Nonzero Levi-Civita coefficients in each polar block:
    # Gamma^r_{theta theta}=-r; Gamma^theta_{r theta}=1/r.
    gamma=np.zeros((5,5,5))
    for off,rad in ((0,r),(2,R)):
      gamma[off,off+1,off+1]=-rad
      gamma[off+1,off,off+1]=1/rad
      gamma[off+1,off+1,off]=1/rad
    return B,g,gamma

def chart_metric_cos(a,b,q):
    B,g,_=chart(q); ia=np.linalg.solve(B,a);ib=np.linalg.solve(B,b)
    den=np.sqrt(max(float(ia@g@ia),0)*max(float(ib@g@ib),0))
    return float(ia@g@ib/den) if den>1e-20 else float('nan')

def mapped_transport(v,q0,q1):
    # Exact parallel transport for the flat q kinetic-embedding connection.
    # The representation changes with the chart, but physical vector is fixed.
    B0,_,_=chart(q0);B1,_,_=chart(q1)
    return np.linalg.solve(B1,B0@np.linalg.solve(B0,v))

def check_christoffel(q):
    B,g,G=chart(q); y=np.array([np.linalg.norm(q[:2]), np.arctan2(q[1],q[0]),
                 np.linalg.norm(q[2:4]),np.arctan2(q[3],q[2]),q[4]])
    errs=[]
    for k in range(5):
        h=1e-5*max(1,abs(y[k]));u=y.copy();v=y.copy();u[k]+=h;v[k]-=h
        def metric(yy):return np.diag([1,yy[0]**2,1,yy[2]**2,1.])
        dg=(metric(u)-metric(v))/(2*h)
        # metric compatibility: d_k g_ij = Gamma^l_{ki}g_lj + Gamma^l_{kj}g_il
        rhs=np.einsum('li,lj->ij',G[:,k,:],g)+np.einsum('lj,il->ij',G[:,k,:],g)
        errs.append(float(np.max(np.abs(dg-rhs))))
    return max(errs)

def putcsv(filename,rows):
    with (OUT/filename).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def run(smoke=False):
    with ExitStack() as stack:
        parent=load_parent(stack)
        model=PhysicalData(parent,CFG['xi_start'],CFG['xi_end'])
        cent,w=freeze(model); key=CFG['anchor_case']
        anchor=model.get(key,float(CFG['anchor_xi']))
        if smoke:
            s=model.get(key,21.991);ratio=evaluated(s,cent,w)['ratio']
            metricerr=check_christoffel(s['q'])
            if abs(ratio-0.010906895663)>1e-7 or metricerr>2e-6:
                raise RuntimeError('SMOKE_REMOTE_OR_METRIC_COMPATIBILITY_FAIL')
            print('V1854N_PREFLIGHT_PASS remote_ratio',ratio,'metric_defect',metricerr,flush=True)
            return
        OUT.mkdir(exist_ok=True)
        xs=np.linspace(21.7,22.6,601)
        rows=[];maxerr=0.;maxmetric=0.;minimum=None;nearest=None
        for xi in xs:
            st=model.get(key,float(xi));ev=evaluated(st,cent,w)
            B,g,G=chart(st['q']); B0,g0,G0=chart(anchor['q'])
            x=np.linalg.solve(B,ev['base']);y=np.linalg.solve(B,ev['corr'])
            cm=chart_metric_cos(ev['base'],ev['corr'],st['q'])
            err=abs(cm-cos(ev['base'],ev['corr']))
            transport=mapped_transport(anchor['u'],anchor['q'],st['q'])
            transported_phys=B@transport
            transport_defect=magnitude(transported_phys-anchor['u'])
            maxerr=max(maxerr,err,transport_defect)
            metricerr=check_christoffel(st['q']);maxmetric=max(maxmetric,metricerr)
            dq=magnitude(st['q']-anchor['q'])
            row=dict(xi=round(float(xi),10),cancel_ratio=ev['ratio'],q_distance=dq,
                physical_velocity_distance=magnitude(st['u']-anchor['u']),
                source_correction_cos_cartesian=cos(ev['base'],ev['corr']),
                source_correction_cos_covariant_chart=cm,
                source_correction_cos_naive_chart=cos(x,y),
                chart_metric_covariance_defect=err,
                flat_parallel_transport_defect=transport_defect,
                metric_compatibility_defect=metricerr,
                chart_metric_condition=float(np.linalg.cond(g)),
                clock_rate=st['s']+ev['a']@st['u'],
                hessian_norm=magnitude(ev['hess']),gradient_norm=magnitude(ev['grad']))
            rows.append(row)
            if minimum is None or row['cancel_ratio']<minimum['cancel_ratio']:minimum=row
            if nearest is None or row['q_distance']<nearest['q_distance']:nearest=row
        putcsv('chart_covariant_remote_profile.csv',rows)
        import copy
        markers=[]
        for name,row in [('remote_minimum',minimum),('nearest_locus',nearest)]:markers.append(dict(marker=name,**row))
        putcsv('model_connection_markers.csv',markers)
        result=dict(version='v18.54n',classification='CHART_COVARIANT_TRANSPORT_DIAGNOSTIC_ONLY',
          physical_cases=len(model.cases),number_remote_points=len(rows),
          no_new_ivps=True,no_new_fits=True,clock_coefficients_frozen=True,
          metric_definition='flat Cartesian kinetic-embedding metric on physical q (5D); polar chart metric B^T B',
          connection_definition='Levi-Civita of flat 5D physical embedding, represented in polar chart with nonzero Christoffel symbols',
          not_certified='Neither an independent full constitutive 11D kinetic metric nor a nontrivial physical holonomy nor actual dynamical recurrence is established',
          remote_minimum=minimum,nearest_locus=nearest,
          maximum_chart_invariance_error=maxerr,maximum_metric_compatibility_defect=maxmetric,
          max_naive_chart_cos_gap=max(abs(r['source_correction_cos_naive_chart']-r['source_correction_cos_cartesian']) for r in rows),
          physical_transport_is_flat=True)
        (OUT/'report.json').write_text(json.dumps(result,indent=2)+'\n')
        (OUT/'SCIENTIFIC_REPORT_SERVER.md').write_text("""# v18.54n — Constitutive Kinetic Connection & Remote Cancellation Transport Audit

**Classification: CHART_COVARIANT_TRANSPORT_DIAGNOSTIC_ONLY.**

This audit certifies chart covariance of the frozen source/correction comparison
under a coordinate reparameterization of the **physical 5D kinetic embedding**.
The Cartesian connection is flat; polar Christoffel terms are coordinate terms,
not a physical memory mechanism or evidence of nonzero curvature/holonomy.

- No new IVPs; no new clock fit.
- Remote minimum: xi={:.6f}, residual ratio={:.9f}.
- Nearest configuration: xi={:.6f}, residual ratio={:.9f}.
- Maximum metric-covariant dot-product discrepancy={:.3e}.
- Maximum finite-difference metric-compatibility defect={:.3e}.
- Maximum spurious naive polar-chart cosine gap={:.3e}.

The 11D pullback is rank-deficient; its Levi-Civita connection is not uniquely
determined. A full constitutive kinetic connection therefore remains unproved.
No resonator or material-memory claim follows from this audit.
""".format(minimum['xi'],minimum['cancel_ratio'],nearest['xi'],nearest['cancel_ratio'],maxerr,maxmetric,result['max_naive_chart_cos_gap']))
        print('V1854N_AUDIT_COMPLETE',result['classification'],'min_xi',minimum['xi'],'ratio',minimum['cancel_ratio'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');a=p.parse_args();run(a.smoke)
