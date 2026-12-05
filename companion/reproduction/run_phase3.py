#!/usr/bin/env python3
"""Run the fixed R1 reproduction into a new, never overwritten run directory.

Uses the preserved v0.6.1 computational engine without altering its bytes.
The R1 layer owns output routing, event logging, source/environment fingerprints,
new timing and supplementary diagnostics. All failures are retained. No network,
cloud, package installation or publication actions are performed.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
from contextlib import contextmanager
import csv
from datetime import datetime,timezone
from fractions import Fraction
from hashlib import sha256
import importlib.util
import importlib.metadata
import itertools
import json
import os
from pathlib import Path
import platform
import random
import resource
import signal
import statistics
import subprocess
import sys
import time
import traceback
from typing import Any
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parents[1]
ENGINE=BASE/'engine_v0.6.1'
PROTOCOL=BASE/'protocol/phase3_protocol.json'
PROTOCOL_HASH='ad378fd5eb7a936c461e36d6e66e06381de4b3353e3a240460e2a9966358d189'
assert sha256(PROTOCOL.read_bytes()).hexdigest()==PROTOCOL_HASH
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.path.insert(0,str(ENGINE/'scripts'));sys.path.insert(0,str(ENGINE/'src'))
import run_study as s
import independent_negative as independent
import diagnostics


def utc() -> str:return datetime.now(timezone.utc).isoformat()
def digest(p: Path) -> str:return sha256(p.read_bytes()).hexdigest()
def write(p: Path,x: Any) -> None:
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def append(p: Path,x: Any) -> None:
    with p.open('a',encoding='utf-8') as f:
        f.write(json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False)+'\n');f.flush()
def manifest() -> dict[str,Any]:
    roots=['engine_v0.6.1','reproduction','protocol','fixtures']
    return {str(p.relative_to(BASE)):{'bytes':p.stat().st_size,'sha256':digest(p)}
            for root in roots for p in sorted((BASE/root).rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
def environment() -> dict[str,Any]:
    pkgs={x:importlib.metadata.version(x) for x in ['jsonschema','PyYAML','numpy','matplotlib','Pillow']}
    cpu={}
    if Path('/proc/cpuinfo').exists():
        for line in Path('/proc/cpuinfo').read_text().splitlines():
            if line.startswith(('model name','vendor_id','cpu MHz','siblings','cpu cores')):
                k,v=line.split(':',1);cpu.setdefault(k.strip(),v.strip())
    return {'utc':utc(),'python_executable':sys.executable,'python_version':sys.version,
            'platform':platform.platform(),'architecture':platform.machine(),'packages':pkgs,
            'cpu_visible':cpu,'logical_cpu_count':os.cpu_count(),
            'cpu_affinity':sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else None,
            'clock':vars(time.get_clock_info('perf_counter')),
            'thread_environment':{k:os.environ.get(k) for k in ['PYTHONHASHSEED','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','PYTHONDONTWRITEBYTECODE']},
            'upstream_engine_version':s.__version__,'reproduction_layer_version':'R1-candidate.1',
            'actual_runner_sha256':digest(Path(__file__)),
            'actual_upstream_run_study_sha256':digest(ENGINE/'scripts/run_study.py'),
            'checker_sha256':digest(ENGINE/'checker/verify_certificate.py'),
            'independent_negative_sha256':digest(BASE/'reproduction/independent_negative.py'),
            'phase3_protocol_sha256':digest(PROTOCOL),
            'historical_environment':'Not reused as provenance of this run.',
            'limitations':'Local managed Linux environment; no CPU isolation or second-machine replication claimed.'}

@contextmanager
def wall_limit(seconds: int):
    if hasattr(signal,'SIGALRM'):
        old=signal.getsignal(signal.SIGALRM)
        def timeout(sig,frame):raise TimeoutError(f'case exceeded {seconds}s wall clock')
        signal.signal(signal.SIGALRM,timeout);signal.alarm(seconds)
        try:yield
        finally:signal.alarm(0);signal.signal(signal.SIGALRM,old)
    else:yield

def quantile(v,q):
    a=sorted(v);pos=(len(a)-1)*q;lo=int(pos);hi=min(len(a)-1,lo+1)
    return a[lo]+(a[hi]-a[lo])*(pos-lo)

def time_summary(rows: list[dict[str,Any]], rng: random.Random) -> dict[str,Any]:
    g=[r['generation_ms'] for r in rows];c=[r['checker_kernel_ms'] for r in rows]
    medg,medc=statistics.median(g),statistics.median(c)
    result={'case_id':rows[0]['case_id'],'repetitions':len(rows),'claim':rows[0]['claim'],
            'trust_level':rows[0]['trust_level'],'generation_to_checker_ratio':medg/medc,
            'deterministic':all(r['digest_match'] for r in rows),'all_checks_valid':all(r['checker_status']=='VERIFIED' for r in rows)}
    bootg=[];bootc=[];bootr=[]
    for _ in range(3000):
        idx=[rng.randrange(len(rows)) for _ in rows]
        a=statistics.median(g[i] for i in idx);b=statistics.median(c[i] for i in idx)
        bootg.append(a);bootc.append(b);bootr.append(a/b)
    for key,values,boot in [('generation',g,bootg),('checker',c,bootc)]:
        q1,q3=quantile(values,.25),quantile(values,.75);boot.sort()
        result.update({f'{key}_ms_median':statistics.median(values),f'{key}_ms_q1':q1,
                       f'{key}_ms_q3':q3,f'{key}_ms_iqr':q3-q1,f'{key}_ms_min':min(values),f'{key}_ms_max':max(values),
                       f'{key}_ms_ci95_low':boot[int(.025*2999)],f'{key}_ms_ci95_high':boot[int(.975*2999)]})
    bootr.sort();result['ratio_ci95_low']=bootr[int(.025*2999)];result['ratio_ci95_high']=bootr[int(.975*2999)]
    result['bootstrap']='3000 paired-index resamples, shared sequential Random(20261017), empirical percentile endpoints; descriptive only'
    return result


def run(run_id: str) -> int:
    if not run_id or any(x not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-' for x in run_id):
        raise ValueError('run ID must contain only letters, digits, underscore or hyphen')
    out=BASE/'runs'/run_id;out.mkdir(parents=True,exist_ok=False)
    events=out/'commands_and_run_events.jsonl';failures=[]
    def event(kind,**kw):
        append(events,{'utc':utc(),'event':kind,'run_id':run_id,**kw})
    def fail(component,case_id,exc):
        row={'severity':'critical','component':component,'case_id':case_id,
             'category':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()}
        failures.append(row);append(out/'failures.jsonl',row);event('failure',**row)
    start=time.perf_counter();event('start',command=sys.argv,cwd=str(Path.cwd()),pid=os.getpid())
    before=manifest();write(out/'source_manifest_before.json',before)
    write(out/'resolved_environment.json',environment())
    write(out/'protocol_identity.json',{'sha256':PROTOCOL_HASH,'source_manifest_sha256':digest(out/'source_manifest_before.json'),
        'execution_resolution':{'case_timeout_seconds':600,'outer_run_timeout':'none; operator may explicitly interrupt',
        'timing_case_order':'upstream timing_case_definitions order','timing_serialisation':'write current certificate after generator timer and before checker timer',
        'bootstrap':'3000 paired-index resamples for per-case median ratio and component medians; one Random(20261017) stream',
        'historical_source_policy':'preserved engine_v0.6.1; wrapper redirects outputs only; no historical JSON is relabelled as newly generated'}})
    event('source_frozen',file_count=len(before),manifest_sha256=digest(out/'source_manifest_before.json'))
    s.PROTOCOL_DIGEST=PROTOCOL_HASH
    # All output globals are redirected; ROOT remains the preserved source for fixtures.
    s.RESULTS=out/'results';s.RAW=s.RESULTS/'raw';s.PROCESSED=s.RESULTS/'processed'
    s.INSTANCES=s.RESULTS/'instances';s.CANDIDATES=s.RESULTS/'candidates';s.CERTIFICATES=s.RESULTS/'certificates';s.TRACES=s.RESULTS/'traces'
    s.FIGURES=out/'figures';s.VALIDATION=out/'validation';s.ensure_dirs()
    syntax=[]
    for root in [ENGINE/'src',ENGINE/'checker',BASE/'reproduction']:
        for path in sorted(root.rglob('*.py')):
            ast.parse(path.read_text(encoding='utf-8'));syntax.append(str(path.relative_to(BASE)))
    write(out/'syntax.json',{'files':syntax,'all_parsed':True})
    command=[sys.executable,'-m','unittest','discover','-s','tests','-v']
    event('unit_tests_start',command=command,cwd=str(ENGINE))
    tested=subprocess.run(command,cwd=ENGINE,capture_output=True,text=True,timeout=300,
                          env={**os.environ,'PYTHONPATH':str(ENGINE/'src')})
    (out/'unit_tests.log').write_text(tested.stdout+tested.stderr)
    write(out/'unit_tests.json',{'command':command,'returncode':tested.returncode,'scope':'28 upstream tests on preserved release, not on new results'})
    event('unit_tests_end',returncode=tested.returncode)
    if tested.returncode:fail('unit_tests','upstream',RuntimeError('upstream tests failed'))
    for name,schema in [('instance',s.INSTANCE_SCHEMA),('certificate',s.CERTIFICATE_SCHEMA),('trace',s.TRACE_SCHEMA)]:
        s.jsonschema.Draft202012Validator.check_schema(schema)
    # Diagnostic boundary results must not be silently used as replacements for corpus cases.
    event('boundary_start')
    diag=diagnostics.run(s,BASE,out/'boundary')
    for row in diag['boundary_checks']:
        if not row['pass']:fail('boundary',row['name'],RuntimeError(str(row)))
    event('boundary_end',checks=len(diag['boundary_checks']),all_pass=diag['all_pass'])
    # Instrument unchanged upstream per-case functions for immediate checkpoints.
    original_correctness=s.process_correctness_case
    completed_correctness=[]
    def tracked_correctness(**kw):
        cid=kw['case_id'];event('correctness_case_start',case_id=cid)
        print('[correctness]',cid,flush=True)
        try:
            with wall_limit(600):row=original_correctness(**kw)
            row['execution_status']='completed';completed_correctness.append(row)
            append(out/'correctness_case_results.jsonl',row)
            s.write_csv(s.RAW/'correctness_cases.csv',completed_correctness)
            event('correctness_case_end',case_id=cid,agreement=row['agreement'])
            return row
        except Exception as exc:
            fail('correctness',cid,exc)
            return {'case_id':cid,'execution_status':'failed','error':str(exc)}
    s.process_correctness_case=tracked_correctness
    event('correctness_start')
    returned,upstream_failures=s.build_correctness_corpus();failures.extend(upstream_failures)
    correctness=sorted(completed_correctness,key=lambda x:x['case_id'])
    s.write_csv(s.RAW/'correctness_cases.csv',correctness)
    write(out/'correctness_all_attempts.json',returned)
    event('correctness_end',completed=len(correctness),planned=190)
    original_scaling=s.process_scaling_case;completed_scaling=[]
    def tracked_scaling(case_id,*args,**kw):
        event('scaling_case_start',case_id=case_id);print('[scaling]',case_id,flush=True)
        try:
            with wall_limit(600):row=original_scaling(case_id,*args,**kw)
            row['execution_status']='completed';completed_scaling.append(row)
            append(out/'scaling_case_results.jsonl',row);s.write_csv(s.RAW/'scaling_cases.csv',completed_scaling)
            event('scaling_case_end',case_id=case_id);return row
        except Exception as exc:
            fail('scaling',case_id,exc);return {'case_id':case_id,'execution_status':'failed','error':str(exc)}
    s.process_scaling_case=tracked_scaling
    event('scaling_start')
    returned,ff=s.build_scaling_corpus();failures.extend(ff)
    scaling=sorted(completed_scaling,key=lambda x:x['case_id']);s.write_csv(s.RAW/'scaling_cases.csv',scaling)
    write(out/'scaling_all_attempts.json',returned);event('scaling_end',completed=len(scaling),planned=27)
    grid,ff=s.build_grid_audit();failures.extend(ff);s.write_csv(s.RAW/'grid_baseline.csv',grid)
    tight,ff=s.direct_tightness_audit();failures.extend(ff);s.write_csv(s.RAW/'tightness_software_family.csv',tight)
    mutation_dir=out/'mutations';mutation_dir.mkdir()
    positive=[r for r in correctness if r['generated_polarity']=='supportable'];negative=[r for r in correctness if r['generated_polarity']=='unsupported']
    mutations=[]
    for index,row in enumerate(negative[:12]+positive[:12]):
        cid=row['case_id'];inst=json.loads((s.INSTANCES/(cid+'.json')).read_text());cert=json.loads((s.CERTIFICATES/(cid+'.json')).read_text())
        kind,mutant=s.mutate_certificate(cert,index);s.write_json(mutation_dir/f'{index:02d}_{cid}_{kind}.json',mutant)
        try:
            s.CHECKER.verify(inst,mutant);r={'rejected':False,'error_code':'ACCEPTED'}
            fail('mutation',cid,RuntimeError('mutant accepted: '+kind))
        except s.CHECKER.Rejection as exc:r={'rejected':True,'error_code':exc.code}
        code=r['error_code']
        if 'DIGEST' in code:layer='integrity_or_binding'
        elif code in ('UNKNOWN_FIELD','PROBLEM_TYPE','FORMAT','SCHEMA_VERSION') or kind=='problem_type':layer='format_or_model_binding'
        elif 'OUTCOME' in code:layer='objective_reevaluation'
        else:layer='arithmetic_or_proof_consistency'
        mutations.append({'source_case':cid,'mutation':kind,'resealed':True,'layer':layer,**r})
    write(out/'mutation_results.json',mutations);s.write_csv(s.RAW/'mutations.csv',mutations)
    # Generate all eight temporal case objects now; timing is still a separate stage.
    timing_defs=s.timing_case_definitions()
    for cid,inst,cand in timing_defs:
        event('timing_case_object_start',case_id=cid)
        ip,cp,certp,tp=s.case_paths(cid);s.write_json(ip,inst);s.write_json(cp,cand)
        with wall_limit(600):g=s.generate_certificate(inst,cand,context={'case_id':cid,'protocol_sha256':PROTOCOL_HASH})
        s.write_json(certp,g.certificate,canonical=True);s.write_json(tp,g.trace,canonical=True)
        event('timing_case_object_end',case_id=cid)
    # Recheck every new object, schema, subprocess P1 boundary and supplementary arithmetic.
    matching=[];independent_rows=[];manifest_rows=[];bounds=[]
    for certp in sorted(s.CERTIFICATES.glob('*.json')):
        cid=certp.stem;ip=s.INSTANCES/certp.name;cp=s.CANDIDATES/certp.name;tp=s.TRACES/certp.name
        inst=json.loads(ip.read_text());cand=json.loads(cp.read_text());cert=json.loads(certp.read_text());trace=json.loads(tp.read_text())
        try:
            s.jsonschema.Draft202012Validator(s.INSTANCE_SCHEMA).validate(inst)
            s.jsonschema.Draft202012Validator(s.CERTIFICATE_SCHEMA).validate(cert)
            s.jsonschema.Draft202012Validator(s.TRACE_SCHEMA).validate(trace)
            assert cert['candidate']['decision']==cand
            assert cert['provenance']['trace_digest']=='sha256:'+sha256(s.canonical_json_bytes(trace)).hexdigest()
            code,report,_=s.checker_file(ip,certp)
            pc,pr,_=s.checker_process(ip,certp,require_p1=True)
            p1=cert['trust_level']=='P1_FULLY_CHECKABLE'
            assert code==(0 if p1 else 2)
            assert (pc==0)==p1
            r={'case_id':cid,'in_process_code':code,'report':report,'require_p1_code':pc,'require_p1_report':pr,'schemas_valid':True,'trace_binding':True}
            if cert['claim']=='nonnegative_weight_unsupported':
                nr=independent.verify_negative(inst,cert,cand)
                nr.update({'case_id':cid,'instance_file_sha256':digest(ip),'certificate_file_sha256':digest(certp)})
                independent_rows.append(nr);append(out/'independent_negative_reports.jsonl',nr)
                assert nr['support_size']<=nr['p']
                # Actual generator-bound observation, separate from validity acceptance.
                pool=[it['added_difference'] for it in trace['iterations'] if 'added_difference' in it]
                B=max(1,max(abs(int(v)) for d in pool for v in d));H=independent.theorem_bound(nr['p'],B)
                bounds.append({'case_id':cid,'p':nr['p'],'pool_B':B,'mass':nr['coefficient_mass'],'H_p_pool_B':H,'within_bound':nr['coefficient_mass']<=H,'scope':'bound on selected generator pool, not verification of an implicit global B'})
                assert nr['coefficient_mass']<=H
            matching.append(r);append(out/'matching_checker_reports.jsonl',r)
        except Exception as exc:fail('replay',cid,exc)
        manifest_rows.append({'case_id':cid,**{k:digest(p) for k,p in [('instance_sha256',ip),('candidate_sha256',cp),('certificate_sha256',certp),('trace_sha256',tp)]}})
    write(out/'instance_candidate_manifest.json',manifest_rows);write(out/'generator_bound_observations.json',bounds)
    # The timing stage is strictly serial, with no concurrent experimental tasks launched by this script.
    event('timing_batch_start',batch_id='OPTL_R1_FRESH_TIMING_01',warmups=3,repetitions=30,clock='time.perf_counter_ns')
    timing_raw=[];warmups=[];summaries=[];rng=random.Random(20261017)
    for cid,inst,cand in timing_defs:
        print('[timing]',cid,flush=True);event('timing_case_start',case_id=cid)
        ip,cp,certp,tp=s.case_paths(cid)
        expected=digest(certp);case_rows=[]
        for rep in range(-2,31):
            # -2,-1,0: three warmups. 1,...,30: all measured, no trimming.
            with wall_limit(600):
                t0=time.perf_counter_ns()
                generated=s.generate_certificate(inst,cand,context={'case_id':cid,'protocol_sha256':PROTOCOL_HASH})
                gen_ns=time.perf_counter_ns()-t0
            # Serialization, hashing and writing are outside both timed call boundaries.
            bytes_now=s.canonical_json_bytes(generated.certificate)+b'\n';certp.write_bytes(bytes_now)
            match=sha256(bytes_now).hexdigest()==expected
            code,report,checker_ms=s.checker_file(ip,certp)
            rr={'batch_id':'OPTL_R1_FRESH_TIMING_01','case_id':cid,'repetition':rep,
                'phase':'warmup' if rep<=0 else 'measured','generation_ns':gen_ns,
                'generation_ms':gen_ns/1e6,'checker_kernel_ms':checker_ms,'digest_match':match,
                'checker_status':report['status'],'claim':generated.certificate['claim'],
                'trust_level':generated.certificate['trust_level'],**s.certificate_metrics(generated.certificate,generated.trace)}
            append(out/'timing_all_observations.jsonl',rr)
            if not match or code!=0:fail('timing',cid,RuntimeError(f'repetition {rep}: digest={match}, checker_code={code}'))
            if rep<=0:warmups.append(rr)
            else:timing_raw.append(rr);case_rows.append(rr)
        summaries.append(time_summary(case_rows,rng))
        s.write_csv(s.RAW/'timing_repetitions.csv',timing_raw);s.write_csv(s.RAW/'timing_warmups.csv',warmups)
        s.write_csv(s.PROCESSED/'timing_summary.csv',summaries)
        event('timing_case_end',case_id=cid,completed_repetitions=len(case_rows))
    event('timing_batch_end',measured=len(timing_raw),warmups=len(warmups))
    # Mathematical payload comparison, never treating changed provenance hashes as failed mathematics.
    comparisons=[]
    for row in manifest_rows:
        cid=row['case_id'];newc=json.loads((s.CERTIFICATES/(cid+'.json')).read_text())
        oldc=json.loads((ENGINE/'results/certificates'/(cid+'.json')).read_text())
        filtered=lambda x:{k:v for k,v in x.items() if k not in ('provenance','integrity')}
        trace_equal=(s.TRACES/(cid+'.json')).read_bytes()==(ENGINE/'results/traces'/(cid+'.json')).read_bytes()
        nc=json.loads((s.CANDIDATES/(cid+'.json')).read_text());oc=json.loads((ENGINE/'results/candidates'/(cid+'.json')).read_text())
        ni=json.loads((s.INSTANCES/(cid+'.json')).read_text());oi=json.loads((ENGINE/'results/instances'/(cid+'.json')).read_text())
        filt_i=lambda x:{k:v for k,v in x.items() if k!='metadata'}
        r={'case_id':cid,'same_mathematical_certificate':filtered(newc)==filtered(oldc),'same_trace_bytes':trace_equal,
           'same_candidate':nc==oc,'same_semantic_instance':filt_i(ni)==filt_i(oi)}
        comparisons.append(r)
        if not all(v for k,v in r.items() if k!='case_id'):fail('historical_comparison',cid,RuntimeError(str(r)))
    write(out/'historical_vs_new_comparison.json',comparisons)
    if len(correctness)!=190 or len(scaling)!=27 or len(matching)!=225 or len(timing_raw)!=240:
        fail('coverage','counts',RuntimeError(f'correctness={len(correctness)} scaling={len(scaling)} matching={len(matching)} timing={len(timing_raw)}'))
    after=manifest();write(out/'source_manifest_after.json',after)
    unchanged=before==after
    if not unchanged:fail('source_integrity','freeze',RuntimeError('source manifest changed during scientific run'))
    write(out/'all_failures.json',failures)
    counts=Counter(r['report']['status'] for r in matching)
    summ={'run_id':run_id,'status':'PASS_WITH_DECLARED_LIMITATIONS' if not failures else 'FAIL_RETAINED_FOR_DIAGNOSIS',
          'source_unchanged':unchanged,'source_files':len(before),'correctness_completed':len(correctness),
          'correctness_agreements':sum(r['agreement'] for r in correctness),'correctness_classes':dict(Counter(r['ground_class'] for r in correctness)),
          'correctness_trust':dict(Counter(r['trust_level'] for r in correctness)),
          'correctness_negative':sum(r['generated_polarity']=='unsupported' for r in correctness),
          'scaling_completed':len(scaling),'matching_replay':dict(counts),'negative_independent':len(independent_rows),
          'bound_checks':len(bounds),'mutations':len(mutations),'mutation_rejections':sum(r['rejected'] for r in mutations),
          'mutation_layers':dict(Counter(r['layer'] for r in mutations)),
          'grid_tests':len(grid),'grid_misses':sum(r['false_negative'] for r in grid),
          'direct_software_tightness_subsets':sum(r['proper_subsets_checked'] for r in tight),
          'boundary_checks':len(diag['boundary_checks']),'boundary_all_pass':diag['all_pass'],
          'direct_manuscript_tightness_subsets':sum(r['proper_subsets_blocked'] for r in diag['manuscript_sharpness_family']),
          'biobjective_constructions':len(diag['biobjective']),'chain_constructions':len(diag['chain']),
          'timing_measured':len(timing_raw),'timing_warmups':len(warmups),'timing_ratios':[r['generation_to_checker_ratio'] for r in summaries],
          'failures':len(failures),'elapsed_wall_seconds':time.perf_counter()-start,
          'resource_usage':{'self_user_s':resource.getrusage(resource.RUSAGE_SELF).ru_utime,'self_system_s':resource.getrusage(resource.RUSAGE_SELF).ru_stime,
                            'max_rss_KiB_linux':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
          'limitations':['single managed Linux environment; no second-machine replication','not a formal proof of software','historical runner v061 remains unrecovered',
             'unchanged v061 schema; legacy user/context incompatibility retained and diagnosed','timing descriptive only, inherited generator-then-checker order',
             'new outputs do not repair historical provenance or constitute independent external preregistration']}
    write(out/'summary.json',summ);event('end',status=summ['status'],failures=len(failures))
    print(json.dumps(summ,indent=2,sort_keys=True),flush=True)
    return 0 if not failures else 3

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run-id',required=True);args=ap.parse_args()
    try:raise SystemExit(run(args.run_id))
    except Exception as exc:
        out=BASE/'runs'/args.run_id
        if out.is_dir():
            write(out/'fatal_failure.json',{'utc':utc(),'type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()})
        traceback.print_exc();raise SystemExit(4)
