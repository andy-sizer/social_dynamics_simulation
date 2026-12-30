"""Targeted confirmatory 3x3 interaction experiments for Social Dynamics Simulation V2.0.4.

Three pre-specified pairs, three background settings, 30 common seed blocks,
100 years and population 200. One atomic checkpoint per pair/background/cell/seed.
"""
from __future__ import annotations
import argparse, copy, hashlib, itertools, json, math, os, tempfile, traceback
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t as student_t
from social_dynamics_simulation.core.validation.input_validation import (
    require_number,
    validate_config,
)
from social_dynamics_simulation.legacy.v2 import sensitivity_runner as sr
import importlib.util, sys
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('v2model', HERE/'social_dynamics.py')
V2=importlib.util.module_from_spec(spec); sys.modules[spec.name]=V2; spec.loader.exec_module(V2)
PAIRS=[('resource_abundance_multiplier','storage_capacity_per_adult'),('annual_mortality','storage_capacity_per_adult'),('concentration','cooperation')]
BACKGROUNDS={
 'central': {},
 'scarcity_unpredictable': {'resource_abundance_multiplier':0.75,'predictability':0.25,'concentration':0.0,'mobility':0.0,'cooperation':0.0,'sanction_strength':0.0,'spoilage_rate':0.24,'storage_capacity_per_adult':2.5,'annual_mortality':0.04,'annual_birth_probability':0.015,'competitive_effort':0.30,'skill_variation':0.24},
 'abundance_predictable': {'resource_abundance_multiplier':1.25,'predictability':1.0,'concentration':0.5,'mobility':1.0,'cooperation':1.0,'sanction_strength':1.0,'spoilage_rate':0.0,'storage_capacity_per_adult':7.5,'annual_mortality':0.01,'annual_birth_probability':0.055,'competitive_effort':0.0,'skill_variation':0.0},
}
LEVELS={f:sr.FACTORS[f] for pair in PAIRS for f in pair}

def atomic_json(path,obj):
 if not isinstance(path, (str, os.PathLike)) or not str(path).strip():
  raise ValueError("path must be a non-empty filesystem path")
 path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
 fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=path.name+'.',suffix='.tmp')
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as h:
   json.dump(obj,h,separators=(',',':'),allow_nan=False)
   h.write("\n")
  os.replace(tmp,path)
 except Exception:
  try: os.unlink(tmp)
  except FileNotFoundError: pass
  raise

def cfg_for(base,pair,bg,v1,v2):
 validate_config(base)
 if not isinstance(pair,(tuple,list)) or len(pair)!=2 or tuple(pair) not in PAIRS:
  raise ValueError("pair must be one of the declared targeted factor pairs")
 if not isinstance(bg,str) or bg not in BACKGROUNDS:
  raise ValueError("bg must be a declared background name")
 cfg=copy.deepcopy(base)
 for f,val in BACKGROUNDS[bg].items():
  if f=='resource_abundance_multiplier': cfg.resource_abundance=base.resource_abundance*val
  else: setattr(cfg,f,float(val))
 for f,val in zip(pair,(v1,v2)):
  val=require_number(f"value for {f}",val,minimum=0.0)
  if not any(math.isclose(val,float(allowed),rel_tol=0.0,abs_tol=1e-12)
             for allowed in LEVELS[f]):
   raise ValueError(f"value {val} is not a declared level for factor {f}")
  if f=='resource_abundance_multiplier': cfg.resource_abundance=base.resource_abundance*val
  else: setattr(cfg,f,val)
 validate_config(cfg)
 return cfg

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--runs',type=int,default=30); ap.add_argument('--years',type=int,default=100); ap.add_argument('--population',type=int,default=200)
 ap.add_argument('--seed',type=int,default=20261120); ap.add_argument('--output',default='v2_0_4_targeted_interactions'); ap.add_argument('--resume',action='store_true')
 a=ap.parse_args()
 if a.runs < 2 or a.years < 1 or a.population < 1 or a.seed < 0: ap.error('runs must be >=2, years and population >=1, and seed >=0')
 if not isinstance(a.output,str) or not a.output.strip(): ap.error('output must be a non-empty path')
 households=min(a.population,max(1,min(40,a.population//5))); camps=min(households,max(1,min(10,households//2)))
 base=V2.Config(runs=a.runs,years=a.years,population=a.population,households=households,camps=camps,target_population=a.population,seed=a.seed)
 out=Path(a.output); cpdir=out/'checkpoints'; cpdir.mkdir(parents=True,exist_ok=True)
 specdata={'version':'2.0.4','pairs':PAIRS,'backgrounds':BACKGROUNDS,'runs':a.runs,'years':a.years,'population':a.population,'seed':a.seed,'seed_rule':'base_seed + run_index * 7919','model_sha256':hashlib.sha256((HERE/'social_dynamics.py').read_bytes()).hexdigest(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 fp=hashlib.sha256(json.dumps(specdata,sort_keys=True).encode()).hexdigest(); mp=out/'manifest.json'
 if mp.exists() and not a.resume: ap.error('Output exists; use --resume')
 if a.resume:
  if not mp.exists(): ap.error('Missing or incompatible manifest')
  try:
   old_manifest=json.loads(mp.read_text(encoding='utf-8'))
  except (OSError,json.JSONDecodeError) as e:
   ap.error(f'Invalid manifest JSON: {e}')
  if not isinstance(old_manifest,dict) or old_manifest.get('fingerprint')!=fp:
   ap.error('Missing or incompatible manifest')
 manifest={'fingerprint':fp,**specdata,'expected_simulations':len(PAIRS)*len(BACKGROUNDS)*9*a.runs,'status':'running'}
 atomic_json(mp,manifest)
 failures=[]; completed=0
 for pi,pair in enumerate(PAIRS):
  for bg in BACKGROUNDS:
   for i,j in itertools.product(range(3),repeat=2):
    did=f'P{pi}_{bg}_L{i}{j}'
    for run in range(a.runs):
     path=cpdir/f'{did}_R{run:03d}.json'; seed=a.seed+run*7919
     if path.exists():
      try:
       obj=json.loads(path.read_text()); payload=obj.pop('sha256')
       if obj.get('fingerprint')!=fp or obj.get('seed')!=seed or hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()!=payload: raise ValueError('checkpoint integrity mismatch')
       completed+=1; continue
      except Exception as e: raise RuntimeError(f'Invalid checkpoint {path}: {e}')
     try:
      cfg=cfg_for(base,pair,bg,LEVELS[pair[0]][i],LEVELS[pair[1]][j]); frame=V2.run_one(cfg,seed)
      metrics={m:float(frame[m].mean()) for m in sr.METRICS}
      obj={'fingerprint':fp,'pair':pair,'background':bg,'level_1':i,'level_2':j,'run_index':run,'seed':seed,'metrics_time_mean':metrics}
      obj['sha256']=hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest(); atomic_json(path,obj); completed+=1
     except Exception as e: failures.append({'design':did,'run':run,'error':repr(e),'traceback':traceback.format_exc()})
   manifest['completed_simulations']=completed; manifest['failed_simulations']=len(failures); atomic_json(mp,manifest)
 manifest['status']='complete' if completed==manifest['expected_simulations'] and not failures else 'incomplete'; manifest['completed_simulations']=completed; manifest['failed_simulations']=len(failures); atomic_json(mp,manifest)
 (out/'failures.json').write_text(json.dumps(failures,indent=2))
 if manifest['status']!='complete': raise SystemExit(2)
 rows=[]
 for p in cpdir.glob('*.json'):
  o=json.loads(p.read_text()); o.pop('sha256'); m=o.pop('metrics_time_mean'); rows.append({**o,**m})
 df=pd.DataFrame(rows); df.to_csv(out/'targeted_run_results.csv',index=False)
 results=[]
 for pair in PAIRS:
  f1,f2=pair
  for bg in BACKGROUNDS:
   sub=df[(df.pair.apply(lambda x: tuple(x)==pair)) & (df.background==bg)]
   for metric in sr.METRICS:
    pivot=sub.pivot(index='run_index',columns=['level_1','level_2'],values=metric)
    # Two orthogonal 2-df interaction contrasts for a 3x3 table: row and column
    # linear/quadratic contrasts crossed. Report four paired block contrasts.
    coeffs={'linear_x_linear':np.outer([-1,0,1],[-1,0,1]),'linear_x_quadratic':np.outer([-1,0,1],[1,-2,1]),'quadratic_x_linear':np.outer([1,-2,1],[-1,0,1]),'quadratic_x_quadratic':np.outer([1,-2,1],[1,-2,1])}
    for name,mat in coeffs.items():
     vals=[]
     for _,r in pivot.iterrows():
      if all((i,j) in r.index for i in range(3) for j in range(3)):  # pragma: no branch -- a complete study must contain all nine cells; incomplete studies exit before contrasts are built.
       vals.append(float(sum(mat[i,j]*r[(i,j)] for i in range(3) for j in range(3))))
     x=np.asarray(vals,float); n=len(x); mean=float(x.mean()) if n else float('nan'); sd=float(x.std(ddof=1)) if n>1 else float('nan'); se=sd/np.sqrt(n) if n>1 else float('nan'); crit=float(student_t.ppf(.975,n-1)) if n>1 else float('nan')
     results.append({'factor_1':f1,'factor_2':f2,'background':bg,'metric':metric,'interaction_contrast':name,'seed_blocks':n,'mean_contrast':mean,'se':se,'ci95_low':mean-crit*se if n>1 else float('nan'),'ci95_high':mean+crit*se if n>1 else float('nan'),'interpretation':'targeted_factorial_contrast; interpret across backgrounds; no multiplicity correction'})
 pd.DataFrame(results).to_csv(out/'targeted_interaction_contrasts.csv',index=False)
 print(json.dumps(manifest,indent=2))
if __name__=='__main__': main()
