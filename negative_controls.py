#!/usr/bin/env python3
"""Negative controls: corrupted certificates/witnesses must be REJECTED by verify2.
Usage: negative_controls.py cert.json witnesses.json
"""
import sys, json, copy, subprocess, tempfile, os

cert_path, wit_path = sys.argv[1], sys.argv[2]
doc = json.load(open(cert_path))
wits = json.load(open(wit_path))

def run_verify2(obj, is_wit=False):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        json.dump(obj, f); fn = f.name
    args = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify2.py')]
    if is_wit: args += ['--witnesses', fn]
    else: args += [fn]
    r = subprocess.run(args, capture_output=True, text=True)
    os.unlink(fn)
    return r.returncode

def first_lp_leaf(node):
    if 'leaf' in node:
        return node if node['leaf'] == 'lp' else None
    for a, c in node['children']:
        r = first_lp_leaf(c)
        if r is not None: return r
    return None

controls = []

# 1. flip cover flag
d = copy.deepcopy(doc); d['cover'] = not d['cover']
controls.append(('flipped cover flag', run_verify2(d) != 0))

# 2. drop a branch child
d = copy.deepcopy(doc); d['tree']['children'] = d['tree']['children'][:-1]
controls.append(('dropped root child', run_verify2(d) != 0))

# 3. corrupt an LP weight (shrink all weights of first leaf to 1)
d = copy.deepcopy(doc); leaf = first_lp_leaf(d['tree'])
if leaf is not None:
    leaf['weights'] = [[x, 1] for x, w in leaf['weights']]
    controls.append(('LP weights shrunk to 1', run_verify2(d) != 0))
    # 4. move a weight point outside U / duplicate
    d = copy.deepcopy(doc); leaf = first_lp_leaf(d['tree'])
    leaf['weights'] = leaf['weights'] + [leaf['weights'][0]]
    controls.append(('duplicate LP weight point', run_verify2(d) != 0))

# 5. perturb a witness residue until it breaks (try all single changes of first witness)
key = sorted(wits)[0]; n = int(key.split('_q')[0])
broken = None
for p in list(wits[key]):
    for delta in range(1, int(p)):
        w = copy.deepcopy(wits); w[key][p] = (w[key][p] + delta) % int(p)
        ps = [int(x) for x in w[key]]
        if any(all(x % pp != w[key][str(pp)] for pp in ps) for x in range(1, n + 1)):
            broken = w; break
    if broken: break
assert broken is not None, 'no breaking perturbation found'
controls.append(('perturbed witness residue', run_verify2(broken, is_wit=True) != 0))

# 6. drop a prime from witness
w = copy.deepcopy(wits); w[key].pop(sorted(w[key], key=int)[0])
controls.append(('witness prime dropped', run_verify2(w, is_wit=True) != 0))

for name, ok in controls:
    print(('PASS' if ok else 'FAIL'), 'control:', name)
assert all(ok for _, ok in controls)
print('ALL NEGATIVE CONTROLS PASS', len(controls))
