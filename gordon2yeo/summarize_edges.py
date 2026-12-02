# FERN Lab -- 12/1/2026
# Step 2: summarize stable seed edges from Gordon 352 parcels to Yeo-7 networks.

import argparse
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent

p = argparse.ArgumentParser(description='Summarize stable seed edges by Yeo-7 network.')
p.add_argument('inputs', nargs='+', help='edge significance CSVs, one per prediction target')
p.add_argument('--seeds', nargs='+', required=True, help='seed parcels, as matrix index or name (e.g. THALAMUS_LEFT)')
p.add_argument('--lookup', default=HERE / 'data' / 'gordon352_yeo7_lookup.csv')
p.add_argument('--min-stability', type=float, default=1.0, help='keep edges at or above this stability')
p.add_argument('--out-dir', default=HERE / 'results')
args = p.parse_args()

lookup = pd.read_csv(args.lookup, index_col='matrix_index')
labels = lookup['best_match_subcx']
names = lookup['name']
out_dir = Path(args.out_dir)
out_dir.mkdir(parents=True, exist_ok=True)

# target name from file name: edge_significance_<target>.csv -> <target>
csvs = {Path(f).stem.removeprefix('edge_significance_'): f for f in args.inputs}

# seeds given as matrix index or parcel name
seeds = []
for s in args.seeds:
    if s.isdigit():
        seeds.append(int(s))
    elif s in names.values:
        seeds.append(int(names.index[names == s][0]))
    else:
        p.error(f'unknown seed: {s}')

# Gordon parcels NOT mapping back to a Yeo-7 network (labeled 'none' in the lookup)
weak = set(lookup.index[labels == 'none'])
# Edges referenced don't match nodes entered, as matrix indices begin at 0 (matrix index = Gordon parcel - 1).

def seed_friend(a, b):
    a, b = max(a, b), min(a, b)
    return (a, b) if a in seeds else (b, a)

# Edges at/above stability threshold, each in its own row
rows = []
for target, path in csvs.items():
    d = pd.read_csv(path)
    for _, e in d.iterrows():
        if e['Stability'] < args.min_stability:
            continue
        a = int(e['Region A'].split()[1]) # 'Region 123' -> 123
        b = int(e['Region B'].split()[1])
        seed, partner = seed_friend(a, b)
        rows.append({'target': target, 'sign': e['Network'], 'seed': names[seed],
                     'partner': partner, 'partner_name': names[partner], 'label': labels[partner],
                     'stability': e['Stability'], 'nbs_p': e['Stability Significance']})
pd.DataFrame(rows).to_csv(out_dir / 'stable_edges.csv', index=False)

# Possible edges per seed x label (all edges touching a seed)
n_mask = {}
for a in range(len(names)):
    for b in range(a):
        if a in seeds or b in seeds:
            seed, partner = seed_friend(a, b)
            key = (names[seed], labels[partner])
            n_mask[key] = n_mask.get(key, 0) + 1
total_mask = sum(n_mask.values())

# Stable edges per target x sign x seed x label
n_edges = {}
totals = {}
for r in rows:
    group = (r['target'], r['sign'])
    key = group + (r['seed'], r['label'])
    n_edges[key] = n_edges.get(key, 0) + 1
    totals[group] = totals.get(group, 0) + 1

# Seed x label contribution score
out = []
for (target, sign), total in totals.items():
    for (seed, label), possible in n_mask.items():
        n = n_edges.get((target, sign, seed, label), 0)
        out.append({'seed': seed, 'label': label, 'target': target, 'sign': sign, 'n_edges': n,
                    'n_mask': possible, 'contribution': (n / total) / (possible / total_mask)})
pd.DataFrame(out).to_csv(out_dir / 'stable_counts.csv', index=False)

# per target x sign: edge count, largest NBS p, edges on unassigned parcels
print(total_mask, 'mask_edges')
for (target, sign), total in totals.items():
    group = [r for r in rows if r['target'] == target and r['sign'] == sign]
    print(target, sign, 'edges:', total, 'nbs_p_max:', max(r['nbs_p'] for r in group), 'unassigned:',
          sum(r['partner'] in weak for r in group))
