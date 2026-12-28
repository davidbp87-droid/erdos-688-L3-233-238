#!/usr/bin/env python3
"""Second, independent verifier (stdlib only), written differently from verify.py:
iterative stack, uncovered set recomputed from the branch path at every node,
LP leaves checked in exact integer arithmetic, union leaves by direct counting.
Usage: verify2.py cert.json [...] | verify2.py --witnesses witnesses.json
"""
import sys, json

def primes_upto(n):
    out=[]
    for i in range(2,n+1):
        if all(i%d for d in range(2,int(i**0.5)+1)): out.append(i)
    return out

def check_witness(n,q,assign):
    ps=[p for p in primes_upto(n) if p>=q]
    assert sorted(int(p) for p in assign)==ps, "prime set mismatch"
    for x in range(1,n+1):
        assert any(x%p==assign[str(p)] for p in ps), f"x={x} uncovered"

def check_cert(fname):
    doc=json.load(open(fname)); n,q=doc["n"],doc["q"]
    ps=[p for p in primes_upto(n) if p>=q]
    stack=[(doc["tree"],{},tuple(range(1,n+1)))]; leaves={}
    cover=False
    while stack:
        node,path,U=stack.pop()
        U=list(U)
        rem=[p for p in ps if p not in path]
        if "leaf" in node:
            kind=node["leaf"]; leaves[kind]=leaves.get(kind,0)+1
            if kind=="cover":
                assert U==[], "cover leaf but points remain"
                full={str(p):path.get(p,0) for p in ps}
                check_witness(n,q,full); cover=True
            elif kind=="nocover":
                assert rem==[] and U, "nocover leaf invalid"
            elif kind=="union":
                cap=0
                for p in rem:
                    counts={}
                    for x in U: counts[x%p]=counts.get(x%p,0)+1
                    cap+=max(counts.values()) if counts else 0
                assert cap<len(U), f"union leaf fails {cap}>={len(U)} path={path}"
            elif kind=="lp":
                Uset=set(U)
                W={x:w for x,w in node["weights"]}
                assert all(x in Uset and isinstance(w,int) and w>0 for x,w in W.items())
                assert len(W)==len(node["weights"]), "duplicate weight point"
                total=sum(W.values()); s=0
                for p in rem:
                    cs={}
                    for x,w in W.items(): cs[x%p]=cs.get(x%p,0)+w
                    s+=max(cs.values()) if cs else 0
                assert s<total, f"lp leaf fails {s}>={total} path={path}"
            else:
                raise AssertionError(kind)
        else:
            p=node["branch"]; assert p in rem
            residues=sorted(a for a,c in node["children"])
            if node.get("root_reflection"):
                assert path=={}
                assert residues==sorted({min(a,(n+1-a)%p) for a in range(p)})
            else:
                assert residues==list(range(p)), f"branch {p} residues {residues}"
            for a,child in node["children"]:
                path2=dict(path); path2[p]=a
                stack.append((child,path2,tuple(x for x in U if x%p!=a)))
    assert cover==doc["cover"], "cover flag mismatch"
    print(f"OK2 {fname}: n={n} q={q} cover={'YES' if cover else 'NO'} leaves={leaves}")
    return cover

if __name__=="__main__":
    if sys.argv[1]=="--witnesses":
        data=json.load(open(sys.argv[2]))
        for key,assign in sorted(data.items()):
            n,q=key.split("_q"); check_witness(int(n),int(q),assign)
            print(f"OK2 witness {key}")
    else:
        for path in sys.argv[1:]: check_cert(path)
    print("ALL CHECKS PASS (verify2)")
