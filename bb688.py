#!/usr/bin/env python3
"""Exact cover(n,q) decision, subtree checkpointing.
Usage: bb688.py n q outdir [timelimit_seconds]
Decomposes root (reflection symmetry) x second prime into subtrees; each subtree
JSON checkpointed in outdir; reruns skip finished subtrees. Final combined tree
written to outdir/combined.json. Reuses lp_dual/scale_certificate from publish-688.
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lp_cover import lp_dual, scale_certificate, primes_upto, HAVE_HIGHS

class Solver:
    def __init__(self, n, deadline):
        self.n=n; self.deadline=deadline
        self.nodes=0; self.lp_leaves=0; self.union_leaves=0; self.max_depth=0
    def solve(self, U, rem, depth=0):
        self.nodes+=1; self.max_depth=max(self.max_depth,depth)
        if self.nodes % 200 == 0 and time.time() > self.deadline:
            raise TimeoutError(f"deadline at nodes={self.nodes}")
        if len(U)==0: return {"leaf":"cover"}
        if not rem: return {"leaf":"nocover"}
        caps=0
        for p in rem: caps+=int(np.max(np.bincount(U%p,minlength=p)))
        if caps<len(U):
            self.union_leaves+=1; return {"leaf":"union"}
        for attempt in range(4):
            try:
                opt,w=lp_dual(U,rem); break
            except RuntimeError:
                if attempt==3: raise
                time.sleep(1)
        if opt < -1e-9:
            cert=scale_certificate(U,rem,w)
            if cert is not None:
                self.lp_leaves+=1
                return {"leaf":"lp","weights":cert}
        p=rem[0]
        gains=[(int(np.sum(U%p==a)),a) for a in range(p)]
        children=[]
        for g,a in sorted(gains,reverse=True):
            child=self.solve(U[U%p!=a],rem[1:],depth+1)
            children.append([a,child])
        return {"branch":p,"root_reflection":False,"children":children}

def has_cover(node):
    if "leaf" in node: return node["leaf"]=="cover"
    return any(has_cover(c) for a,c in node["children"])

def main():
    n,q,outdir=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    tl=float(sys.argv[4]) if len(sys.argv)>4 else 3600
    only=None
    if len(sys.argv)>5 and sys.argv[5]!='-':
        only=set()
        for tok in sys.argv[5].split(','):
            a,b=tok.split(':'); only.add((int(a),int(b)))
    os.makedirs(outdir,exist_ok=True)
    deadline=time.time()+tl
    ps=[p for p in primes_upto(n) if p>=q]
    U0=np.arange(1,n+1)
    p0,p1=ps[0],ps[1]
    root_children=[]
    total_nodes=0
    for a0 in range(p0):
        ar=(n+1-a0)%p0
        if a0>ar: continue
        Ua=U0[U0%p0!=a0]
        sub_children=[]
        for a1 in range(p1):
            if only is not None and (a0,a1) not in only: continue
            fn=os.path.join(outdir,f"sub_{a0}_{a1}.json")
            if os.path.exists(fn):
                doc=json.load(open(fn))
                print(f"skip {a0} {a1} nodes={doc['nodes']} cover={doc['cover']}",flush=True)
            else:
                solver=Solver(n,deadline)
                t0=time.time()
                tree=solver.solve(Ua[Ua%p1!=a1],ps[2:],depth=2)
                doc={"n":n,"q":q,"prefix":[[p0,a0],[p1,a1]],"cover":has_cover(tree),
                     "nodes":solver.nodes,"lp_leaves":solver.lp_leaves,
                     "union_leaves":solver.union_leaves,"max_depth":solver.max_depth,
                     "seconds":round(time.time()-t0,2),"tree":tree}
                with open(fn+".tmp",'w') as f: json.dump(doc,f)
                os.rename(fn+".tmp",fn)
                print(f"done {a0} {a1} nodes={doc['nodes']} lp={doc['lp_leaves']} "
                      f"union={doc['union_leaves']} depth={doc['max_depth']} "
                      f"cover={doc['cover']} sec={doc['seconds']}",flush=True)
            total_nodes+=doc["nodes"]
            sub_children.append([a1,doc["tree"]])
            if doc["cover"]:
                print("COVER FOUND in subtree",a0,a1,flush=True)
        root_children.append([a0,{"branch":p1,"root_reflection":False,"children":sub_children}])
    if only is not None:
        print("PARTIAL worker done"); return
    tree={"branch":p0,"root_reflection":True,"children":root_children}
    cover=has_cover(tree)
    doc={"n":n,"q":q,"cover":cover,"nodes":total_nodes,
         "backend":"highspy" if HAVE_HIGHS else "scipy","tree":tree}
    with open(os.path.join(outdir,"combined.json"),'w') as f: json.dump(doc,f)
    print(f"RESULT n={n} q={q} cover={'YES' if cover else 'NO'} subtree_nodes={total_nodes}")

if __name__=="__main__": main()
