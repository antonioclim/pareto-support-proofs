"""Replay the fixed shortest-path corpus against the recorded source hash and separate exact reference."""
from fractions import Fraction as Q
from itertools import combinations
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def simple_paths_and_outcomes(instance):
    # Independent from project feasibility/evaluation/enumeration modules.
    g=instance["problem"]
    ts=instance["objective_transform"]
    by_tail={n:[] for n in g["nodes"]}
    by_id={e["id"]:e for e in g["edges"]}
    for e in g["edges"]: by_tail[e["tail"]].append(e)
    def evaluate(path):
        node=g["source"]; seen={node}; raw=[int(v) for v in g["objective_constants"]]
        assert path
        for eid in path:
            e=by_id[eid]; assert e["tail"]==node
            node=e["head"]; assert node not in seen; seen.add(node)
            raw=[a+int(b) for a,b in zip(raw,e["costs"])]
        assert node==g["target"]
        return tuple((1 if t["sense"]=="min" else -1)*int(t["multiplier"])*v+int(t["offset"]) for t,v in zip(ts,raw))
    output=[]
    def dfs(node,seen,path):
        if node==g["target"]:
            output.append((tuple(path),evaluate(path)));return
        for e in by_tail[node]:
            if e["head"] not in seen: dfs(e["head"],seen|{e["head"]},path+[e["id"]])
    dfs(g["source"],{g["source"]},[])
    return dict(output),evaluate


def scalar(y,w): return sum((Q(v)*a for v,a in zip(y,w)),Q(0))


def explicit_supported(outcomes,candidate):
    rows=[tuple(v-c for v,c in zip(y,candidate)) for y in set(outcomes) if y!=candidate]
    if not rows:return True
    weights={Q(0),Q(1)}
    for a,b in combinations(rows,2):
        slope=(a[0]-a[1])-(b[0]-b[1])
        if slope:
            t=Q(b[1]-a[1],slope)
            if 0<=t<=1:weights.add(t)
    return max(min(t*r[0]+(1-t)*r[1] for r in rows) for t in weights)>=0


def own_potential_proof(instance,weights,proof,evaluate,expected):
    g=instance["problem"]; ts=instance["objective_transform"]
    outcome=evaluate(proof["minimiser_decision"]["edge_ids"])
    assert tuple(int(v) for v in proof["minimiser_outcome"])==outcome
    assert Q(proof["minimum_value"])==scalar(outcome,weights)==expected
    edges={e["id"]:e for e in g["edges"]}
    canonical_cost=lambda e:sum((w*(1 if t["sense"]=="min" else -1)*int(t["multiplier"])*int(c) for w,t,c in zip(weights,ts,e["costs"])),Q(0))
    constant=sum((w*((1 if t["sense"]=="min" else -1)*int(t["multiplier"])*int(c)+int(t["offset"])) for w,t,c in zip(weights,ts,g["objective_constants"])),Q(0))
    reachable={g["source"]}
    changed=True
    while changed:
        changed=False
        for e in edges.values():
            if e["tail"] in reachable and e["head"] not in reachable:reachable.add(e["head"]);changed=True
    potentials={n:Q(v) for n,v in proof["node_potentials"].items()}
    assert set(potentials)==reachable and potentials[g["source"]]==0
    for e in edges.values():
        if e["tail"] in reachable:assert potentials[e["head"]]<=potentials[e["tail"]]+canonical_cost(e)
    path_value=sum((canonical_cost(edges[e]) for e in proof["minimiser_decision"]["edge_ids"]),Q(0))
    assert Q(proof["path_value"])==path_value==potentials[g["target"]]
    assert Q(proof["constant_value"])==constant and path_value+constant==expected


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--source-root",type=Path,required=True)
    parser.add_argument("--frozen-oracle-sha256",required=True)
    args=parser.parse_args()
    source=args.source_root.resolve()
    oracle_path=source/"src/pareto_support_proofs/oracles.py"
    assert digest(oracle_path)==args.frozen_oracle_sha256,"oracles.py differs from explicitly frozen source"
    for item in json.loads((HERE/"PRE_EXECUTION_MANIFEST.json").read_text()):
        assert digest(HERE/item["path"])==item["sha256"],"fixed QA input changed"
    tracked=list((source/"src").rglob("*.py"))+[source/"checker/verify_certificate.py"]
    source_before={str(p.relative_to(source)):digest(p) for p in sorted(tracked)}
    # Project modules are imported after the source and input hashes have been checked.
    sys.path.insert(0,str(source/"src"))
    from pareto_support_proofs.oracles import solve_scalar
    from pareto_support_proofs.generator import generate_certificate
    from pareto_support_proofs.instance import validate_instance
    spec=importlib.util.spec_from_file_location("ac3_matching_checker",source/"checker/verify_certificate.py")
    checker=importlib.util.module_from_spec(spec);sys.modules[spec.name]=checker;spec.loader.exec_module(checker)
    protocol=json.loads((HERE/"FIXED_PROTOCOL.json").read_text())
    weights=[tuple(Q(v) for v in row) for row in protocol["weights"]]
    cases=[json.loads(line) for line in (HERE/"FIXED_CASES.jsonl").read_text().splitlines()]
    stats={"cases":0,"scalar_queries":0,"independent_path_and_optimum_checks":0,"independent_P1_potential_checks":0,
           "generator_cases":0,"generator_supported":0,"generator_unsupported":0,"matching_P1_certificates":0,
           "boundary_weight_queries":0,"maximum_simple_paths":0,"failures":[]}
    reports=[]
    for case in cases:
        model=case["instance"];validate_instance(model)
        paths,evaluate=simple_paths_and_outcomes(model)
        assert len(paths)==case["simple_path_count_preparation"] and paths
        stats["maximum_simple_paths"]=max(stats["maximum_simple_paths"],len(paths))
        row={"case_id":case["case_id"],"family":case["family"],"simple_paths":len(paths),"scalar_results":[]}
        for w in weights:
            expected=min(scalar(y,w) for y in paths.values())
            answer=solve_scalar(model,w)
            assert tuple(answer.decision["edge_ids"]) in paths
            assert answer.outcome==evaluate(answer.decision["edge_ids"])
            assert answer.scalar_value==expected==scalar(answer.outcome,w)
            assert answer.trust_level=="P1_FULLY_CHECKABLE" and answer.proof_type=="shortest_path_potentials_v1"
            own_potential_proof(model,w,answer.proof,evaluate,expected)
            stats["scalar_queries"]+=1;stats["independent_path_and_optimum_checks"]+=1;stats["independent_P1_potential_checks"]+=1
            stats["boundary_weight_queries"]+=int(any(v==0 for v in w))
            row["scalar_results"].append({"weights":[str(v) for v in w],"minimum":str(expected),"edge_ids":answer.decision["edge_ids"]})
        if case["generation_check"]:
            candidate=evaluate(case["candidate"]["edge_ids"])
            expected=explicit_supported(paths.values(),candidate)
            generated=generate_certificate(model,case["candidate"])
            cert=generated.certificate
            assert (cert["claim"]!="nonnegative_weight_unsupported")==expected
            checked=checker.verify(model,cert)
            assert checked["status"]=="VERIFIED" and checked["verification_level"]=="P1_FULLY_CHECKABLE"
            assert cert["trust_level"]=="P1_FULLY_CHECKABLE"
            stats["generator_cases"]+=1;stats["generator_supported" if expected else "generator_unsupported"]+=1;stats["matching_P1_certificates"]+=1
            if expected:
                payload=cert["positive_payload"];w=tuple(Q(v) for v in payload["weights"])
                optimum=min(scalar(y,w) for y in paths.values())
                assert scalar(candidate,w)==optimum
                own_potential_proof(model,w,payload["oracle"]["proof"],evaluate,optimum)
            else:
                atoms=cert["negative_payload"]["atoms"]
                assert len(atoms)<=2
                sums=[0,0]
                for atom in atoms:
                    coeff=int(atom["coefficient"]);assert coeff>0
                    y=evaluate(atom["decision"]["edge_ids"])
                    for i in range(2):sums[i]+=coeff*(y[i]-candidate[i])
                assert all(v<=-1 for v in sums)
            row["generation"]={"claim":cert["claim"],"fully_verified":True,"oracle_calls":len(generated.trace["iterations"])}
            assert len(generated.trace["iterations"])<=len(set(paths.values()))
        stats["cases"]+=1;reports.append(row)
    assert stats["cases"]==protocol["case_count"] and stats["generator_cases"]==protocol["generator_case_count"]
    source_after={str(p.relative_to(source)):digest(p) for p in sorted(tracked)}
    assert source_before==source_after
    output=HERE/"results";output.mkdir(exist_ok=True)
    (output/"CASE_RESULTS.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in reports))
    (output/"SUMMARY.json").write_text(json.dumps({"source_root":str(source),"frozen_oracle_sha256":args.frozen_oracle_sha256,"source_unchanged":True,"source_files":source_before,"QA_input_manifest_sha256":digest(HERE/"PRE_EXECUTION_MANIFEST.json"),"statistics":stats,"scope":"Finite exhaustive/seeded supplemental checks; not independent human certification; no benchmark timing"},indent=2)+"\n")
    print(json.dumps(stats,indent=2))

if __name__=="__main__":main()
