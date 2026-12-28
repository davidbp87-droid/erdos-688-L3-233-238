#!/usr/bin/env python3
"""Depth-3 subtree decomposition: bb3.py n q outdir timelimit [spec a0:a1:a2,...]
Without spec: combine existing sub_*.json into combined.json (all must exist)."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from bb688 import Solver, has_cover
from lp_cover import primes_upto, HAVE_HIGHS

def main():
    n,q,outdir=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    tl=float(sys.argv[4]) if len(sys.argv)>4 else 7200
    os.makedirs(outdir,exist_ok=True)
    ps=[p for p in primes_upto(n) if p>=q]
    p0,p1,p2=ps[0],ps[1],ps[2]
    U0=np.arange(1,n+1)
    reps=[a for a in range(p0) if a<=(n+1-a)%p0]
    if len(sys.argv)>5:
        spec=[]
        for tok in sys.argv[5].split(','):
            a,b,c=tok.split(':'); spec.append((int(a),int(b),int(c)))
        deadline=time.time()+tl
        for a0,a1,a2 in spec:
            fn=os.path.join(outdir,f"sub_{a0}_{a1}_{a2}.json")
            if os.path.exists(fn):
                print("skip",a0,a1,a2,flush=True); continue
            U=U0[(U0%p0!=a0)&(U0%p1!=a1)&(U0%p2!=a2)]
            solver=Solver(n,deadline); t0=time.time()
            tree=solver.solve(U,ps[3:],depth=3)
            doc={"n":n,"q":q,"prefix":[[p0,a0],[p1,a1],[p2,a2]],"cover":has_cover(tree),
                 "nodes":solver.nodes,"lp_leaves":solver.lp_leaves,
                 "union_leaves":solver.union_leaves,"max_depth":solver.max_depth,
                 "seconds":round(time.time()-t0,2),"tree":tree}
            with open(fn+".tmp",'w') as f: json.dump(doc,f)
            os.rename(fn+".tmp",fn)
            print(f"done {a0} {a1} {a2} nodes={doc['nodes']} cover={doc['cover']} sec={doc['seconds']}",flush=True)
        print("PARTIAL worker done"); return
    # combine
    total=0; root=[]
    for a0 in reps:
        ch1=[]
        for a1 in range(p1):
            ch2=[]
            for a2 in range(p2):
                fn=os.path.join(outdir,f"sub_{a0}_{a1}_{a2}.json")
                doc=json.load(open(fn)); total+=doc["nodes"]
                ch2.append([a2,doc["tree"]])
            ch1.append([a1,{"branch":p2,"root_reflection":False,"children":ch2}])
        root.append([a0,{"branch":p1,"root_reflection":False,"children":ch1}])
    tree={"branch":p0,"root_reflection":True,"children":root}
    doc={"n":n,"q":q,"cover":has_cover(tree),"nodes":total,
         "backend":"highspy" if HAVE_HIGHS else "scipy","tree":tree}
    with open(os.path.join(outdir,"combined.json"),'w') as f: json.dump(doc,f)
    print(f"RESULT n={n} q={q} cover={'YES' if doc['cover'] else 'NO'} subtree_nodes={total}")

if __name__=="__main__": main()
