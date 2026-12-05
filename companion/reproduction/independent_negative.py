#!/usr/bin/env python3
"""Additional mathematical check of negative certificates, not a format/P1 checker.

Author: Antonio Clim.
This module imports neither the project's generator nor its standalone checker.
It re-evaluates feasibility and objectives of all supplied decisions and checks
positive integral coefficients and strict coordinatewise negativity. It accepts
mathematically valid nonprimitive or nonsparse combinations; that does NOT imply
acceptance by the narrower historical serialisation contract. Authentication,
full envelope/schema validation and positive optimality proofs are outside scope.
"""
from __future__ import annotations
import argparse
from fractions import Fraction
from functools import reduce
from hashlib import sha256
import json
from math import gcd, isqrt
from pathlib import Path
import re
from typing import Any

class ArithmeticRejection(ValueError):
    pass

def require(test: bool, message: str) -> None:
    if not test:
        raise ArithmeticRejection(message)

def integer(x: Any) -> int:
    require(isinstance(x, str) and re.fullmatch(r'0|-?[1-9][0-9]*', x) is not None,
            'noncanonical integer string')
    return int(x)

def rational(x: Any) -> Fraction:
    require(isinstance(x,str) and re.fullmatch(r'(0|-?[1-9][0-9]*)/[1-9][0-9]*',x) is not None,
            'noncanonical rational string')
    a,b = x.split('/')
    q = Fraction(int(a),int(b))
    require(str(q.numerator)+'/'+str(q.denominator)==x,'unreduced rational')
    return q

def pairs(items: list[tuple[str, Any]]) -> dict[str,Any]:
    d: dict[str,Any]={}
    for k,v in items:
        require(k not in d,'duplicate JSON member')
        d[k]=v
    return d

def load(path: Path) -> Any:
    def bad(x: str):
        raise ArithmeticRejection('JSON nonfinite constant: '+x)
    return json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_constant=bad)

def int_vector(v: Any, n: int) -> list[int]:
    require(isinstance(v,list) and len(v)==n,'wrong vector length')
    return [integer(x) for x in v]

def evaluate(instance: dict[str,Any], decision: dict[str,Any]) -> tuple[int,...]:
    """Evaluate four documented instance families, rejecting infeasible decisions."""
    require(isinstance(instance,dict) and isinstance(decision,dict),'objects required')
    require(instance.get('format')=='pareto-support-instance','unknown instance format')
    require(instance.get('schema_version')=='1.0.0','unknown instance version')
    ts=instance['objective_transform']; require(isinstance(ts,list) and len(ts)>0,'missing transformations')
    p=len(ts); model=instance['problem']; family=model['type']
    transform=[]
    for t in ts:
        require(t['sense'] in ('min','max'),'invalid objective sense')
        mul=integer(t['multiplier']); require(mul>0,'nonpositive multiplier')
        transform.append((mul if t['sense']=='min' else -mul,integer(t['offset'])))
    raw: list[int]
    if family=='explicit_image':
        require(set(decision)=={'id'} and isinstance(decision['id'],str),'invalid explicit decision')
        alts=model['alternatives']; require(isinstance(alts,list) and len(alts)>0,'empty image')
        ids=[a['id'] for a in alts]
        require(all(isinstance(x,str) and x for x in ids) and len(set(ids))==len(ids),'invalid/duplicate IDs')
        values={a['id']:int_vector(a['raw_objectives'],p) for a in alts}
        require(decision['id'] in values,'explicit decision not feasible')
        raw=values[decision['id']]
    elif family=='binary_linear':
        n=model['n']; require(type(n) is int and n>=1,'invalid n')
        require(set(decision)=={'bits'} and isinstance(decision['bits'],str),'invalid binary decision')
        bits=decision['bits']; require(len(bits)==n and set(bits)<=set('01'),'invalid bitstring')
        b=[int(x) for x in bits]
        for row in model['constraints']:
            cs=int_vector(row['coefficients'],n); rhs=integer(row['rhs'])
            v=sum(a*x for a,x in zip(cs,b)); sense=row['sense']
            require(sense in ('<=','>=','='),'invalid constraint relation')
            require((v<=rhs if sense=='<=' else v>=rhs if sense=='>=' else v==rhs),'infeasible binary decision')
        objs=model['objectives']; require(isinstance(objs,list) and len(objs)==p,'wrong objectives')
        raw=[integer(o['constant'])+sum(a*x for a,x in zip(int_vector(o['coefficients'],n),b)) for o in objs]
    elif family=='assignment':
        n=model['n']; require(type(n) is int and n>=1,'invalid assignment n')
        require(set(decision)=={'permutation'},'invalid assignment fields')
        perm=decision['permutation']
        require(isinstance(perm,list) and len(perm)==n and all(type(x) is int for x in perm)
                and sorted(perm)==list(range(n)),'infeasible assignment')
        objs=model['objectives']; require(isinstance(objs,list) and len(objs)==p,'wrong objectives')
        raw=[]
        for obj in objs:
            require(isinstance(obj['costs'],list) and len(obj['costs'])==n,'invalid matrix')
            mat=[int_vector(row,n) for row in obj['costs']]
            raw.append(integer(obj['constant'])+sum(mat[i][j] for i,j in enumerate(perm)))
    elif family=='shortest_path':
        require(set(decision)=={'edge_ids'},'invalid path fields')
        ids=decision['edge_ids']; require(isinstance(ids,list) and len(ids)>0
                and all(isinstance(x,str) for x in ids),'empty/invalid edge sequence')
        nodes=model['nodes']; require(isinstance(nodes,list) and len(set(nodes))==len(nodes),'invalid nodes')
        src,dst=model['source'],model['target']; require(src in nodes and dst in nodes and src!=dst,'invalid terminals')
        edges={}
        for e in model['edges']:
            require(e['id'] not in edges and e['tail'] in nodes and e['head'] in nodes,'invalid edge')
            costs=int_vector(e['costs'],p)
            require(all(costs[i]*transform[i][0]>=0 for i in range(p)),'negative canonical edge costs outside adapter domain')
            edges[e['id']]=(e['tail'],e['head'],costs)
        raw=int_vector(model['objective_constants'],p); node=src; visited={src}
        for eid in ids:
            require(eid in edges,'unlisted edge')
            tail,head,costs=edges[eid]
            require(tail==node and head not in visited,'discontinuous or nonsimple path')
            visited.add(head); node=head
            raw=[a+b for a,b in zip(raw,costs)]
        require(node==dst,'path does not reach target')
    else:
        raise ArithmeticRejection('unsupported family')
    return tuple(m*x+offset for (m,offset),x in zip(transform,raw))

def theorem_bound(p: int, B: int) -> int:
    # ceil(p^(p/2+1) B^(p-1)), computed without floating point.
    n=p**(p+2)*max(1,B)**(2*p-2)
    r=isqrt(n)
    return r+(r*r<n)

def verify_negative(instance: dict[str,Any], certificate: dict[str,Any],
                    expected_candidate: Any | None=None) -> dict[str,Any]:
    require(certificate.get('claim')=='nonnegative_weight_unsupported','not a negative claim')
    require(certificate.get('problem_type')==instance['problem']['type'],'model type mismatch')
    candidate=certificate['candidate']; decision=candidate['decision']
    if expected_candidate is not None:
        require(decision==expected_candidate,'certificate is for a different candidate')
    y0=evaluate(instance,decision); p=len(y0)
    require(tuple(int_vector(candidate['outcome'],p))==y0,'candidate outcome mismatch')
    payload=certificate['negative_payload']; atoms=payload['atoms']
    require(isinstance(atoms,list) and len(atoms)>0,'no atoms')
    coeffs=[]; diffs=[]
    for atom in atoms:
        a=integer(atom['coefficient']); require(a>0,'nonpositive coefficient')
        y=evaluate(instance,atom['decision'])
        require(tuple(int_vector(atom['outcome'],p))==y,'atom outcome mismatch')
        coeffs.append(a); diffs.append(tuple(v-u for v,u in zip(y,y0)))
    A=sum(coeffs)
    sums=tuple(sum(a*d[i] for a,d in zip(coeffs,diffs)) for i in range(p))
    require(all(v<=-1 for v in sums),'not strictly negative in every coordinate')
    require(integer(payload['coefficient_sum'])==A,'coefficient mass mismatch')
    require(tuple(int_vector(payload['coordinate_sums'],p))==sums,'stored sums mismatch')
    margin=Fraction(min(-v for v in sums),A)
    require(rational(payload['strict_margin'])==margin,'stored margin mismatch')
    B=max(abs(v) for d in diffs for v in d)
    return {'status':'ARITHMETIC_CONFIRMED','scope':'negative feasibility/objectives/integer inequality only; not envelope, authenticity or positive proof',
            'p':p,'support_size':len(atoms),'coefficient_mass':A,
            'coefficient_gcd':reduce(gcd,coeffs),'coordinate_sums':list(sums),
            'strict_margin':f'{margin.numerator}/{margin.denominator}',
            'selected_difference_bound':B,
            'mass_within_selected_B_existence_bound':A<=theorem_bound(p,max(1,B)),
            'sparse':len(atoms)<=p,'primitive':reduce(gcd,coeffs)==1,
            'note':'Bound flags are descriptive. They do not determine mathematical acceptance.'}

def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--instance',type=Path,required=True); ap.add_argument('--certificate',type=Path,required=True)
    ap.add_argument('--candidate',type=Path); args=ap.parse_args()
    try:
        r=verify_negative(load(args.instance),load(args.certificate),load(args.candidate) if args.candidate else None)
        r['instance_file_sha256']=sha256(args.instance.read_bytes()).hexdigest()
        r['certificate_file_sha256']=sha256(args.certificate.read_bytes()).hexdigest()
        print(json.dumps(r,sort_keys=True)); return 0
    except (ArithmeticRejection,KeyError,TypeError,ValueError,OSError) as e:
        print(json.dumps({'status':'REJECTED','error':str(e)},sort_keys=True)); return 1
if __name__=='__main__':
    raise SystemExit(main())
