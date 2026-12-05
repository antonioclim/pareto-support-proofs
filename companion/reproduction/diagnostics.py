"""Fixed R1 boundary, construction, format and compatibility diagnostics.
These are distinct from the 190 historical correctness cases.
"""
from __future__ import annotations
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
from itertools import combinations
import json
from math import gcd
from pathlib import Path
from typing import Any
import independent_negative as ind


def explicit(rows: list[list[int]]) -> dict[str,Any]:
    p=len(rows[0])
    return {'format':'pareto-support-instance','schema_version':'1.0.0',
            'objective_transform':[{'sense':'min','multiplier':'1','offset':'0'} for _ in range(p)],
            'problem':{'type':'explicit_image','alternatives':[{'id':f'x{i}','raw_objectives':list(map(str,y))} for i,y in enumerate(rows)]}}

def loadmod(path: Path, name: str):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod

def new_envelope(s, instance, coefficients: list[int], decisions: list[dict[str,Any]]):
    c=s.generate_certificate(instance,{'id':'x0'}).certificate
    c=deepcopy(c); y0=ind.evaluate(instance,{'id':'x0'})
    atoms=[]
    for a,d in zip(coefficients,decisions):
        atoms.append({'coefficient':str(a),'decision':d,'decision_digest':s.CHECKER.digest_label(d),
                      'outcome':list(map(str,ind.evaluate(instance,d)))})
    atoms.sort(key=lambda a:s.canonical_json_bytes(a['decision']))
    sums=[sum(int(a['coefficient'])*(int(a['outcome'][i])-y0[i]) for a in atoms) for i in range(len(y0))]
    margin=Q(min(-v for v in sums),sum(coefficients))
    c['negative_payload']={'atoms':atoms,'coefficient_sum':str(sum(coefficients)),
                          'coordinate_sums':list(map(str,sums)),
                          'strict_margin':f'{margin.numerator}/{margin.denominator}',
                          'normalisation':'primitive-positive-integers-gcd-1'}
    return s.reseal(c)

def run(s, base: Path, out: Path) -> dict[str,Any]:
    out.mkdir(parents=True,exist_ok=True)
    rows=[]; cases=[]
    def check(name, layer, fn):
        try:
            details=fn()
            rows.append({'name':name,'layer':layer,'pass':True,'details':details})
        except Exception as exc:
            rows.append({'name':name,'layer':layer,'pass':False,'exception':type(exc).__name__,'message':str(exc)})
        print('[boundary]',name,rows[-1]['pass'],flush=True)
    def classify(name, instance, polarity, *, weights=None):
        cand={'id':'x0'}
        result=s.generate_certificate(instance,cand,context={'case_id':name,'protocol_sha256':s.PROTOCOL_DIGEST})
        c=result.certificate;r=s.CHECKER.verify(instance,c)
        assert s.claim_polarity(c['claim'])==polarity
        assert r['status']=='VERIFIED'
        if weights is not None:
            assert list(map(Q,c['positive_payload']['weights']))==list(map(Q,weights))
        nr=None
        if polarity=='unsupported':nr=ind.verify_negative(instance,c,cand)
        # Separate complete-image test using the frozen full-image baseline.
        evaluated=s.enumerate_evaluated(instance)
        ground=s.exact_ground_truth(s.evaluate_decision(instance,cand),evaluated)
        assert ground['supportable']==(polarity=='supportable')
        for typ,payload in [('instance',instance),('candidate',cand),('certificate',c),('trace',result.trace)]:
            s.write_json(out/f'{name}_{typ}.json',payload)
        cases.append(name)
        return {'claim':c['claim'],'weights':c.get('positive_payload',{}).get('weights'),
                'ground_class':ground['semantic_class'],'independent_negative':nr}
    defs=[
      ('no_alternative',[[0,0]],'supportable',None),
      ('duplicate_candidate_outcomes',[[0,0],[0,0],[1,1]],'supportable',None),
      ('zero_weight_dominated_candidate',[[1,0],[0,0]],'supportable',['0','1']),
      ('zero_margin_nondominated',[[0,0,0],[-1,1,0],[1,-2,0]],'supportable',['0','0','1']),
      ('strict_domination_one_atom',[[1,1],[0,0]],'unsupported',None),
      ('worked_supportable',[[4,4],[0,10],[10,0]],'supportable',None),
      ('worked_unsupported',[[6,6],[0,10],[10,0]],'unsupported',None),
    ]
    for name, points, claim, weights in defs:
        check(name,'mathematical_and_matching_format',lambda n=name,p=points,c=claim,w=weights: classify(n,explicit(p),c,weights=w))
    transformed=explicit([[6,-6],[0,-10],[10,0]])
    transformed['objective_transform']=[{'sense':'min','multiplier':'2','offset':'7'}, {'sense':'max','multiplier':'3','offset':'-9'}]
    check('objective_transform_min_max_scaling_offsets','feasibility_objective',lambda:classify('transformed',transformed,'unsupported'))
    def bad_candidate():
        inst=explicit([[0,0],[1,1]])
        try:s.generate_certificate(inst,{'id':'missing'})
        except ValueError:return {'expected_rejection':'infeasible explicit decision'}
        raise AssertionError('infeasible candidate accepted')
    check('candidate_feasibility','feasibility',bad_candidate)
    def degenerate():
        from pareto_support_proofs.exact import primal_margin_exact,dual_margin_exact,primitive_integer_certificate
        d=[(-1,-1),(-2,-2)]
        a=primal_margin_exact(d);b=dual_margin_exact(d)
        assert a.value==b.value==-2
        # Strict-LP basis [second q, epsilon, first slack] with zero slack basic value.
        matrix=[[-2,1,1],[-2,1,0],[1,0,0]]
        sol=s.solve_square_independent(matrix,[Q(0),Q(0),Q(1)])
        assert sol==(Q(1),Q(2),Q(0))
        support,coeffs,A,sums,margin=primitive_integer_certificate(d,b)
        assert len(support)==1 and sums==(-2,-2)
        return {'basis':matrix,'basic_values':['1','2','0'],'zero_basic_slack':True,'sigma':'-2/1'}
    check('degenerate_optimal_basis','exact_linear_algebra',degenerate)
    def gcd_test():
        inst=explicit([[6,6],[0,10],[10,0]])
        c=new_envelope(s,inst,[2,2],[{'id':'x1'},{'id':'x2'}])
        r=ind.verify_negative(inst,c,{'id':'x0'});assert r['coefficient_gcd']==2
        try:s.CHECKER.verify(inst,c)
        except s.CHECKER.Rejection as exc:assert exc.code=='NEGATIVE_NOT_PRIMITIVE';code=exc.code
        else:raise AssertionError('nonprimitive canonical object accepted')
        norm=new_envelope(s,inst,[1,1],[{'id':'x1'},{'id':'x2'}]);assert s.CHECKER.verify(inst,norm)['status']=='VERIFIED'
        s.write_json(out/'nonprimitive_but_mathematically_valid.json',c)
        return {'mathematics':'valid','historical_format_rejection':code,'normalised':'VERIFIED'}
    check('gcd_normalisation','format_vs_mathematics',gcd_test)
    def nonsparse():
        inst=explicit([[0,0],[-1,-1],[-2,-1],[-1,-2]])
        c=new_envelope(s,inst,[1,1,1],[{'id':'x1'},{'id':'x2'},{'id':'x3'}])
        assert ind.verify_negative(inst,c)['status']=='ARITHMETIC_CONFIRMED'
        try:s.CHECKER.verify(inst,c)
        except s.CHECKER.Rejection as exc:assert exc.code=='NEGATIVE_SUPPORT_SIZE';code=exc.code
        else:raise AssertionError('nonsparse format accepted')
        s.write_json(out/'nonsparse_but_mathematically_valid.json',c)
        return {'mathematics':'valid','historical_format_rejection':code}
    check('nonsparse_valid_combination','format_vs_mathematics',nonsparse)
    def nonminimal():
        inst=explicit([[0,0],[-1,-2],[-2,-1]])
        c=new_envelope(s,inst,[101,100],[{'id':'x1'},{'id':'x2'}])
        r=ind.verify_negative(inst,c);assert not r['mass_within_selected_B_existence_bound']
        assert s.CHECKER.verify(inst,c)['status']=='VERIFIED'
        return {'mass':201,'H2_B2':8,'valid_and_accepted':True,'meaning':'Existence of a small certificate does not bound every valid certificate.'}
    check('valid_primitive_nonminimal_mass','existence_vs_output',nonminimal)
    def perturb():
        ans=[]
        for delta in (Q(49,100),Q(1,2)):
            value=Q(-1)+2*delta
            assert (value<0)==(delta<Q(1,2))
            ans.append({'delta':str(delta),'coordinate_average':str(value),'strict':value<0})
        return {'eta':'1/1','threshold':'1/2','cases':ans,'feasibility':'fixed','integral_minus_one_not_claimed_after_real_perturbation':True}
    check('real_perturbation_below_and_at_threshold','exact_rational',perturb)
    def parser_cases():
        strings={'duplicate':'{"a":1,"a":2}','nonfinite':'{"a":NaN}','floating':'{"a":0.1}'}
        codes={}
        for name,text in strings.items():
            path=out/f'malformed_{name}.json';path.write_text(text)
            try:s.CHECKER.canonical_json_bytes(s.CHECKER.load_json_strict(str(path)))
            except s.CHECKER.Rejection as exc:codes[name]=exc.code
            else:raise AssertionError('malformed JSON accepted: '+name)
        return codes
    check('malformed_JSON','parser_or_canonicalisation',parser_cases)
    def schema():
        inst=explicit([[6,6],[0,10],[10,0]]);c=s.generate_certificate(inst,{'id':'x0'}).certificate
        c['schema_version']='9.9.9';c=s.reseal(c)
        try:s.CHECKER.verify(inst,c)
        except s.CHECKER.Rejection as exc:return {'rejected':True,'error':exc.code}
        raise AssertionError('unknown schema accepted')
    check('unknown_schema','format',schema)
    def forgery():
        inst=explicit([[6,6],[0,10],[10,0]]);c=s.generate_certificate(inst,{'id':'x0'}).certificate
        tests=[]
        for kind in ('outcome','coefficient','sum','candidate'):
            d=deepcopy(c)
            if kind=='outcome':d['negative_payload']['atoms'][0]['outcome'][0]='777'
            if kind=='coefficient':d['negative_payload']['atoms'][0]['coefficient']='0'
            if kind=='sum':d['negative_payload']['coordinate_sums'][0]='-777'
            if kind=='candidate':d['candidate']['decision']={'id':'no_such_id'}
            try:ind.verify_negative(inst,d)
            except ind.ArithmeticRejection as exc:tests.append({'mutation':kind,'rejected':True,'reason':str(exc)})
            else:raise AssertionError('independent verifier accepted corruption')
        return tests
    check('independent_verifier_rejects_forged_math','independent_arithmetic',forgery)
    def compatibility():
        old=loadmod(base/'fixtures/legacy060_checker.py','compat_legacy')
        i60=json.loads((base/'fixtures/legacy060_instances.json').read_text())
        c60=json.loads((base/'fixtures/legacy060_certificates.json').read_text())
        i61=json.loads((base/'fixtures/release061_instances.json').read_text())
        c61=json.loads((base/'fixtures/release061_certificates.json').read_text())
        items=[]
        for label,checker,inst,cert,expect in [('060_on_060',old,i60,c60,True),('061_on_061',s.CHECKER,i61,c61,True),
                                          ('060_on_061',old,i61,c61,False),('061_on_060',s.CHECKER,i60,c60,False)]:
            try:r=checker.verify(inst,cert);ok=True;code=r['status']
            except checker.Rejection as exc:ok=False;code=exc.code
            assert ok==expect
            if not ok:assert code=='UNKNOWN_FIELD'
            items.append({'combination':label,'accepted':ok,'code':code})
        return {'scope':'one actual historical case per version; not full legacy corpus replay','observations':items}
    check('historical_user_context_compatibility','versioned_format',compatibility)
    # Exact constructive diagnostics, reported independently of generated corpus.
    bi=[]
    for B in range(2,26):
        u=(B,-(B-1));v=(-(B-1),B-2);a,b=2*B-3,2*B-1
        sums=[a*u[i]+b*v[i] for i in range(2)]
        assert sums==[-1,-1]
        excluded=0
        for mass in range(2,4*B-4):
            for x in range(1,mass):
                y=mass-x;assert not all(x*u[i]+y*v[i]<0 for i in range(2));excluded+=1
        bi.append({'B':B,'a':a,'b':b,'mass':a+b,'all_smaller_positive_pairs_excluded':excluded})
    chain=[]
    for p in range(2,9):
        for B in range(2,11):
            a=[sum(B**k for k in range(j+1)) for j in range(p)]
            sums=[B*a[j]-a[j+1] for j in range(p-1)]+[-a[0]]
            assert sums==[-1]*p
            chain.append({'p':p,'B':B,'coefficients':a,'mass':sum(a),'coordinate_sums':sums})
    paper=[]
    for p in range(2,9):
        # Manuscript family, distinct from the equivalent sharpness family in upstream software.
        cols=[[2*p-3 if i==j else -2 for i in range(p)] for j in range(p)]
        assert [sum(col[i] for col in cols) for i in range(p)]==[-1]*p
        blocked=0
        for size in range(1,p):
            for subset in combinations(range(p),size):
                assert Q(2*len(subset),2*p-1)<1;blocked+=1
        paper.append({'p':p,'proper_subsets_blocked':blocked,'uniform_sum':[-1]*p})
    result={'boundary_checks':rows,'generated_boundary_ids':cases,'all_pass':all(r['pass'] for r in rows),
            'biobjective':bi,'chain':chain,'manuscript_sharpness_family':paper,
            'scope':'Boundary diagnostics and exact finite checks of proved constructions; not new prevalence data.'}
    s.write_json(out/'diagnostic_summary.json',result)
    return result
