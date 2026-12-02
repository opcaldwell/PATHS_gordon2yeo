# FERN Lab -- 12/1/2026
# Step 1: label each Gordon-333 parcel with its best-overlapping Yeo-7 network (subcortical keep structure names).

import argparse
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
from nibabel.processing import resample_from_to

HERE = Path(__file__).resolve().parent

p = argparse.ArgumentParser(description='Build the Gordon 352 -> Yeo-7 lookup table.')
p.add_argument('--gordon', default=HERE / 'atlases' / 'Parcels_MNI_111.nii.gz', help='Gordon parcels, MNI 1mm')
p.add_argument('--yeo', default=HERE / 'atlases' / 'Yeo2011_7Networks_MNI152_FreeSurferConformed1mm_LiberalMask.nii.gz',
               help='Yeo-7 networks, MNI 1mm')
p.add_argument('--names', default=HERE / 'data' / 'pconn_parcel_names.txt', help='parcel names in matrix order')
p.add_argument('--min-voxels', type=int, default=50, help='min overlapping voxels to assign a network')
p.add_argument('--out', default=HERE / 'data' / 'gordon352_yeo7_lookup.csv')
args = p.parse_args()

# import Gordon/Yeo-7 parcellations in MNI space
gordon = nib.load(args.gordon)
yeo = nib.funcs.squeeze_image(nib.load(args.yeo))
names = pd.read_csv(args.names, header=None)[0]

# assign each voxel its Gordon + Yeo-7 label
yeo_on_gordon = resample_from_to(yeo, gordon, order=0)
g = np.asarray(gordon.dataobj).astype(int)
y = np.asarray(yeo_on_gordon.dataobj).astype(int)

# calc voxels per parcel x Yeo network
inside = g > 0
counts = pd.crosstab(g[inside], y[inside]).drop(columns=0)

# winning network (Gordon parcels get ONE Yeo-7 label), min voxel overlap
yeo_p = counts.idxmax(axis=1).where(counts.max(axis=1) >= args.min_voxels)

# lookup - one row per matrix index in pconn order
yeo_short = {1: 'visual', 2: 'smn', 3: 'dan', 4: 'van', 5: 'limbic', 6: 'fpn', 7: 'dmn'}
parts = names.str.extract(r'^(\d+)_([LR])_(.+)$')
lookup = pd.DataFrame({'name': names})
lookup.index.name = 'matrix_index'
lookup['gordon_parcel_number'] = parts[0].astype('Int64')
lookup['hemisphere'] = parts[1].fillna(names.str.extract(r'_(LEFT|RIGHT)$')[0].str[0])
structure = names.str.replace(r'_(LEFT|RIGHT)$', '', regex=True).str.title()
lookup['best_match_subcx'] = np.where(parts[0].notna(),
lookup['gordon_parcel_number'].map(yeo_p.map(yeo_short)).fillna('none'), structure)

lookup.to_csv(args.out)
print(lookup['best_match_subcx'].value_counts())
