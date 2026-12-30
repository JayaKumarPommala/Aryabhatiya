"""Opt-in structured tracing of the actual Python calculation stack.

No mutation of astronomical kernels or caching policy. The caller owns
the investigation logger; every monitored invocation is counted, and a
bounded number of complete numeric input/return checkpoints per stage
is logged. A separate semantic trace records each native phase and edge.
Local run logs never enter the public payload.
"""
from collections import Counter
from contextlib import contextmanager
from fractions import Fraction
from inspect import isfunction
from math import isfinite
from pathlib import Path
import sys

# Select astronomy, time-keeping, geometry and numerical solver modules.
# Instrument functions at the actual call boundary, not copied equations.
MODULES=frozenset(('canon','aryabhatiya','gola','pattern_audit','joint_sphuta_audit',
    'kali_state_audit','reverse_samskara_audit','lunar_projection_audit',
    'first_sphuta_audit','evection_audit','eclipse_residual_audit',
    'intersection_audit','pata_audit','grahananirnaya_audit','nilakantha_audit',
    'eclipse_pipeline_audit'))

def scalar(x,depth=0):
    if x is None or isinstance(x,(bool,int,str)):return x
    if isinstance(x,float):return x if isfinite(x) else str(x)
    if isinstance(x,Fraction):return {'exact':str(x),'value':float(x)}
    if depth>=3:return '<'+type(x).__name__+'>'
    if isinstance(x,dict):return {str(k):scalar(v,depth+1) for k,v in list(x.items())[:32]}
    if isinstance(x,(tuple,list)):return [scalar(v,depth+1) for v in x[:32]]
    if isfunction(x):return x.__qualname__
    return '<'+type(x).__name__+'>'

@contextmanager
def trace_calculations(log, *, label, samples=1):
    """Profile actual selected Python calls, preserve an existing profiler.

    First N returns of each distinct function are logged with input and
    computed locals; all invocation counts are included in a final record.
    C math primitives and cache hits do not enter Python function frames.
    """
    counts=Counter();returns=Counter();pending={};previous=sys.getprofile()
    if previous is not None and not callable(previous):
        raise RuntimeError('Stop the existing native profiler before starting calculation tracing')
    def profile(frame,event,arg):
        if previous is not None:previous(frame,event,arg)
        if event not in ('call','return'):return
        module=frame.f_globals.get('__name__','')
        if module=='__main__':module=Path(frame.f_code.co_filename).stem
        if module not in MODULES:return
        code=frame.f_code
        if module=='eclipse_pipeline_audit' and code.co_name in ('native','run','compare','trace_phase','backend_trace','<module>'):return
        key=module+'.'+code.co_qualname
        if event=='call':
            counts[key]+=1
            if counts[key]<=samples:
                n=code.co_argcount+code.co_kwonlyargcount
                pending[id(frame)]=(key,{k:scalar(frame.f_locals.get(k)) for k in code.co_varnames[:n]})
        elif event=='return':
            returns[key]+=1
            p=pending.pop(id(frame),None)
            if p:
                vals={k:scalar(v) for k,v in frame.f_locals.items() if k not in ('self','f','q','clock','log') and not callable(v)}
                log('calculation_return',trace=label,kernel=key,args=p[1],locals=vals,result=scalar(arg))
    log('calculation_trace_start',trace=label,samples_per_function=samples)
    sys.setprofile(profile)
    try:yield counts
    finally:
        sys.setprofile(previous)
        log('calculation_trace_coverage',trace=label,calls=dict(sorted(counts.items())),returns=dict(sorted(returns.items())),unclosed=len(pending))
