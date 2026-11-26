#!/usr/bin/env python3
"""Full authenticated parent-chain inspection without nonlinear replay."""
from contextlib import ExitStack
from run_audit import stage_parent
with ExitStack() as stack:
    zmod,torq,tsource,traces,bgeom,vgeom,pmat,anc=stage_parent(stack)
    if len(traces)!=6:raise RuntimeError('ANCESTRY_NOT_SIX_PHYSICAL_TRACES')
    for tag in traces:
        if tag+'__times' not in pmat or tag+'__B0_lift' not in pmat:
            raise RuntimeError('V1854C_MATRIX_GENEALOGY_MISSING '+tag)
        if pmat[tag+'__B0_lift'].shape!=(61,6,5,5):
            raise RuntimeError('V1854C_MATRIX_GENEALOGY_SHAPE_INVALID '+tag)
print('AUTHENTIC_V1854C_FULL_ANCESTRY_AND_54C_MATRIX_PREFLIGHT_PASS')
