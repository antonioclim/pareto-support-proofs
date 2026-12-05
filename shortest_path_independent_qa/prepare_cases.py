"""Prepare the fixed shortest-path validation corpus without importing project code."""
from itertools import product
import hashlib
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent


def edge(identifier, tail, head, costs):
    return {"id": identifier, "tail": tail, "head": head,
            "costs": [str(v) for v in costs]}


def instance(nodes, edges, transforms=None, constants=None):
    return {"format": "pareto-support-instance", "schema_version": "1.0.0",
            "objective_transform": transforms or [{"sense": "min", "multiplier": "1", "offset": "0"} for _ in range(2)],
            "problem": {"type": "shortest_path", "nodes": nodes, "source": "s", "target": "t",
                        "edges": edges, "objective_constants": constants or ["0", "0"]}}


def enumerate_simple_paths(model):
    graph = model["problem"]
    outgoing = {node: [] for node in graph["nodes"]}
    for item in graph["edges"]:
        outgoing[item["tail"]].append(item)
    for group in outgoing.values():
        group.sort(key=lambda item: item["id"])
    paths = []
    def visit(node, visited, chosen):
        if node == graph["target"]:
            paths.append(tuple(chosen))
            return
        for item in outgoing[node]:
            if item["head"] not in visited:
                visit(item["head"], visited | {item["head"]}, chosen + [item["id"]])
    visit(graph["source"], {graph["source"]}, [])
    return sorted(paths)


def build():
    cases = []
    def add(identifier, model, generation=True, family="named"):
        paths = enumerate_simple_paths(model)
        if not paths:
            return False
        # Fixed input selection independent of all classifier/proof results.
        cases.append({"case_id": identifier, "family": family, "instance": model,
                      "candidate": {"edge_ids": list(paths[-1])},
                      "generation_check": generation,
                      "simple_path_count_preparation": len(paths)})
        return True
    add("N01_selfloop_target_zero", instance(["s", "t"], [edge("z", "s", "t", (1,1)), edge("a", "t", "t", (0,0))]))
    add("N02_two_internal_zero_cycle", instance(["s", "a", "b", "t"], [edge("z1","s","a",(0,0)), edge("z2","s","b",(0,0)), edge("a1","a","b",(0,0)), edge("a2","b","a",(0,0)), edge("t1","a","t",(1,1))]))
    add("N03_parallel_ties_and_source_loop", instance(["s","a","t"], [edge("p2","s","a",(0,0)), edge("p1","s","a",(0,0)), edge("l0","s","s",(0,0)), edge("end","a","t",(0,0))]))
    add("N04_zero_weight_cycle", instance(["s","a","t"], [edge("z","s","a",(0,2)), edge("a","a","t",(0,1)), edge("b","t","a",(0,3)), edge("direct","s","t",(1,0))]))
    add("N05_disconnected_cycle", instance(["s","t","u","v"], [edge("st","s","t",(0,0)), edge("uv","u","v",(0,0)), edge("vu","v","u",(0,0))]))
    add("N06_three_tradeoff_paths", instance(["s","a","b","t"], [edge("sa","s","a",(0,1)), edge("at","a","t",(0,1)), edge("sb","s","b",(1,0)), edge("bt","b","t",(1,0)), edge("direct","s","t",(2,2)), edge("ab","a","b",(0,0)), edge("ba","b","a",(0,0))]))
    add("N07_mixed_sense_affine", instance(["s","a","t"], [edge("a","s","a",(0,-2)), edge("b","a","t",(1,0)), edge("c","s","t",(1,-1)), edge("loop","a","a",(0,0))], [{"sense":"min","multiplier":"2","offset":"7"},{"sense":"max","multiplier":"3","offset":"-11"}], ["-5","4"]))
    # Exhaustive directed simple graph structure: six ordered non-loop arcs,
    # each absent or with one of three canonical cost vectors.
    nodes=["s","a","t"]
    arcs=[(a,b) for a in nodes for b in nodes if a!=b]
    choices=[None,(0,0),(1,0),(0,1)]
    skipped=0
    for code, states in enumerate(product(range(4), repeat=6)):
        edges=[edge(f"e{index}",a,b,choices[state]) for index,((a,b),state) in enumerate(zip(arcs,states)) if state]
        if not add(f"E{code:04d}",instance(nodes,edges),generation=code%97==0,family="exhaustive_three_nodes"):
            skipped+=1
    # Fixed seeds; dense enough to contain cycles/parallel edges while keeping
    # independent complete simple-path enumeration small.
    for seed in range(7311,7359):
        rng=random.Random(seed)
        count=4+(seed%3)
        ns=["s"]+[f"n{k}" for k in range(1,count-1)]+["t"]
        es=[]
        def costs():
            return tuple(0 if rng.random()<0.65 else rng.randrange(1,4) for _ in range(2))
        for i in range(len(ns)-1):
            es.append(edge(f"zchain{i}",ns[i],ns[i+1],costs()))
        for a in ns:
            for b in ns:
                if rng.random()<0.28:
                    es.append(edge(f"r{len(es):02d}",a,b,costs()))
        a,b=ns[0],ns[1]
        es.append(edge("parallel1",a,b,(0,1)))
        es.append(edge("parallel0",a,b,(0,1)))
        add(f"R{seed}",instance(ns,es),generation=True,family="seeded_four_to_six_nodes")
    protocol={"phase":"AC3","purpose":"Independent exact shortest-path oracle invariant QA; no benchmark timing",
              "native_execution_requires":"Matching recorded oracles.py SHA-256 and a fixed input manifest",
              "independent_reference":"Own complete enumeration of simple edge paths and own objective transformations; no project imports during preparation",
              "exhaustive_domain":{"nodes":["s","a","t"],"ordered_arcs":arcs,"arc_states":["absent",[0,0],[1,0],[0,1]],"total_structures":4096,"infeasible_structures_skipped":skipped},
              "fixed_seeds":list(range(7311,7359)),"named_fixtures":7,
              "weights":[["1","0"],["0","1"],["1/2","1/2"],["1/3","2/3"],["2/3","1/3"]],
              "candidate_rule":"Lexicographically largest simple edge-ID path; selected before native source execution",
              "generator_subset_rule":"All named and seeded cases; exhaustive graph code divisible by97",
              "checks":["native scalar value equals minimum over independently enumerated simple paths","native returned edge path is feasible and simple by own evaluator","native P1 potentials independently checked on every scalar query","selected native generator classifications compared with exact complete-image bi-objective lower envelope","selected certificates accepted by matching checker and own negative arithmetic/positive scalar proof"],
              "case_count":len(cases),"generator_case_count":sum(c["generation_check"] for c in cases)}
    payload="".join(json.dumps(c,sort_keys=True,separators=(",",":"))+"\n" for c in cases)
    (HERE/"FIXED_CASES.jsonl").write_text(payload)
    (HERE/"FIXED_PROTOCOL.json").write_text(json.dumps(protocol,indent=2)+"\n")
    manifest=[]
    for name in ["prepare_cases.py","run_invariant_qa.py","FIXED_CASES.jsonl","FIXED_PROTOCOL.json","INVARIANT_PROOF.md"]:
        p=HERE/name
        manifest.append({"path":name,"size_bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
    (HERE/"PRE_EXECUTION_MANIFEST.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps({"cases":len(cases),"generator_cases":protocol["generator_case_count"],"case_sha256":hashlib.sha256((HERE/"FIXED_CASES.jsonl").read_bytes()).hexdigest(),"native_project_imports_or_executions":0},indent=2))

if __name__=="__main__":
    build()
