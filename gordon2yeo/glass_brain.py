# FERN Lab -- 12/1/2026
# Step 3 (optional): glass-brain maps of the cortical parcels in stable seed edges.

import argparse
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
from nilearn import plotting

HERE = Path(__file__).resolve().parent

p = argparse.ArgumentParser(description='Plot stable-edge partner parcels on a glass brain.')
p.add_argument('--gordon', default=HERE / 'atlases' / 'Parcels_MNI_111.nii.gz', help='Gordon parcels, MNI 1mm')
p.add_argument('--edges', default=HERE / 'results' / 'stable_edges.csv', help='output of summarize_edges.py')
p.add_argument('--fig-dir', default=HERE / 'results' / 'figures')
args = p.parse_args()

gordon = nib.load(args.gordon)
g = np.asarray(gordon.dataobj).astype(int)
edges = pd.read_csv(args.edges)
fig_dir = Path(args.fig_dir)
fig_dir.mkdir(parents=True, exist_ok=True)
cmaps = {'positive': 'Reds', 'negative': 'Blues'}

# brain volume where each Gordon parcel gets a value
def paint(values):
    img = np.zeros(g.shape)
    for parcel, v in values.items():
        img[g == parcel] = v
    return nib.Nifti1Image(img, gordon.affine)

def glass(img, title, cmap, vmax, file):
    plotting.plot_glass_brain(img, display_mode='lyrz', colorbar=True, cmap=cmap, vmin=0, vmax=vmax,
                              threshold=0.5, resampling_interpolation='nearest', title=title,
                              output_file=fig_dir / file)

# cortical partners only (matrix index 0-332 = Gordon parcel 1-333)
cortical = edges[edges['partner'] < 333]
print(len(edges) - len(cortical), 'of', len(edges), 'edges go to subcortical partners (not drawn)')

# 1) per target x sign: parcel value = number of seeds it links to
n_seeds = edges['seed'].nunique()
for (target, sign), e in cortical.groupby(['target', 'sign']):
    values = {}
    for p in e['partner']:
        values[p + 1] = values.get(p + 1, 0) + 1
    glass(paint(values), f'{target} {sign}', cmaps[sign], n_seeds, f'{target}_{sign}.png')

# 2) comparison: parcel value = number of targets it appears in
n_targets = edges['target'].nunique()
for sign, e in cortical.groupby('sign'):
    values = {}
    for _, p in set(zip(e['target'], e['partner'])):
        values[p + 1] = values.get(p + 1, 0) + 1
    glass(paint(values), f'number of targets ({sign})', cmaps[sign], n_targets, f'overlap_{sign}.png')
