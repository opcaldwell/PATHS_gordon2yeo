# gordon2yeo

Map Gordon-333 cortical parcels (+19 subcortical structures) to Yeo-7 networks, then summarize which networks carry the stable edges from a set of seed regions.

1. **`build_lookup.py`**: labels each Gordon parcel with the Yeo-7 network it overlaps most in MNI space. The output is `data/gordon352_yeo7_lookup.csv`.
2. **`summarize_edges.py`**: reads edge-stability CSVs (one per prediction target), keeps the stable edges that touch your seed parcels, and scores each seed × network for over- or under-representation.
3. **`glass_brain.py`** (optional): plots the cortical partner parcels from step 2 on glass brains.

A precomputed lookup table ships in `data/`, so step 1 is only needed if you want to rebuild it, for example with a different overlap threshold.

## Install

Python 3.9 or newer:

```bash
pip install -r requirements.txt
```

## Atlases (not included)

Download these into `atlases/`, or pass their paths with `--gordon` / `--yeo`.

| File | Source |
|---|---|
| `Parcels_MNI_111.nii.gz` | Gordon et al. 2016, 333 parcels, MNI 1mm. NeuroVault collection [1058](https://neurovault.org/collections/1058/) ([direct download](https://neurovault.org/media/images/1058/Parcels_MNI_111.nii.gz)) |
| `Yeo2011_7Networks_MNI152_FreeSurferConformed1mm_LiberalMask.nii.gz` | Yeo et al. 2011, 7 networks, MNI152 1mm. Ships with FreeSurfer in `$FREESURFER_HOME/average/Yeo_JNeurophysiol11_MNI152/`. See the [FreeSurfer wiki page](https://surfer.nmr.mgh.harvard.edu/fswiki/CorticalParcellation_Yeo2011) and the [Yeo lab CBIG repository](https://github.com/ThomasYeoLab/CBIG/tree/master/stable_projects/brain_parcellation/Yeo2011_fcMRI_clustering) |

## Usage

```bash
# 1) (optional) rebuild the lookup table
python build_lookup.py

# 2) summarize stable edges for your seeds (matrix index or parcel name)
python summarize_edges.py path/to/edge_significance_*.csv \
    --seeds THALAMUS_LEFT THALAMUS_RIGHT \
    --min-stability 1.0

# 3) (optional) glass-brain figures
python glass_brain.py
```

Run any script with `-h` to see all of its options. By default, outputs go to `results/`.

## Inputs

**Parcel order.** `data/pconn_parcel_names.txt` lists the 352 parcels in the row order of the connectivity matrix: 333 Gordon cortical parcels (`<parcel>_<hemi>_<community>`), then 19 subcortical structures. Matrix indices are 0-based, so matrix index *i* is Gordon parcel *i + 1*.

**Edge CSVs (step 2).** Use one file per prediction target. The target name is taken from the file name: `edge_significance_<target>.csv` gives `<target>`. Each file needs these columns:

| Column | Example | Meaning |
|---|---|---|
| `Network` | `positive` / `negative` | sign of the edge set |
| `Region A`, `Region B` | `Region 107` | 0-based matrix index |
| `Stability` | `1.0` | fraction of model iterations that selected the edge |
| `Stability Significance` | `0.002` | NBS p-value |

## Outputs

**`data/gordon352_yeo7_lookup.csv`** has one row per matrix index. Column `best_match_subcx` holds the Yeo-7 label (`visual`, `smn`, `dan`, `van`, `limbic`, `fpn`, `dmn`) for cortical parcels and the structure name for subcortical ones. A cortical parcel that overlaps no network by at least `--min-voxels` (default 50) is labeled `none`. With the atlases above, three parcels get `none`: Gordon parcels 18, 19 and 314.

**`results/stable_edges.csv`** has one row per stable edge: target, sign, seed, partner parcel, partner network, stability and NBS p.

**`results/stable_counts.csv`** has one row per target × sign × seed × network:

- `n_edges`: stable edges from the seed to that network
- `n_mask`: all possible edges from the seed to that network. The candidate edges are every edge that touches at least one seed.
- `contribution` = `(n_edges / stable edges in target × sign) / (n_mask / all mask edges)`. A value above 1 means the network appears among the stable edges more often than its share of candidate edges would predict.

## References

- Gordon EM, Laumann TO, Adeyemo B, Huckins JF, Kelley WM, Petersen SE (2016). Generation and evaluation of a cortical area parcellation from resting-state correlations. *Cerebral Cortex*, 26(1), 288–303. https://doi.org/10.1093/cercor/bhu239
- Yeo BTT, Krienen FM, Sepulcre J, et al. (2011). The organization of the human cerebral cortex estimated by intrinsic functional connectivity. *Journal of Neurophysiology*, 106(3), 1125–1165. https://doi.org/10.1152/jn.00338.2011
