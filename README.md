# WeldStress AI

Research archive for **Representation-Induced Sensitivity in Learning Stress Fields from Scanned Weld Geometries** by Gürhan Tokgöz and Eda Avanoğlu Sıcacık.

[Manuscript reproducibility release v1.0.0](https://github.com/grhntkgz/weldstress-ai/releases/tag/manuscript-v1.0.0) · [Historical release](https://github.com/grhntkgz/weldstress-ai/releases/tag/reproducibility-2026-10-24) · [Figure index](reproducibility/FIGURE_REPRODUCTION_INDEX.csv) · [Table index](reproducibility/TABLE_REPRODUCTION_INDEX.csv)

## Research overview and scientific motivation

Observation-dependent geometric representation can substantially affect learned stress-field predictions at unchanged physical surface points. Cropping a measured surface changes the observed support and can also change centering, coordinate spans and normal statistics supplied to a model. This archive preserves controlled comparisons with original point identities, coordinates, T0 evaluation weights and FE reference fields held fixed.

The central diagnostic compares a frozen N1 model at the same **17,955 visible query points per specimen**: normalized L2 is **0.1232** under FULL observation, **0.3997** for a left-aligned 43 mm window, and **0.1200** after replacing selected descriptors with their FULL-derived values on that identical restricted support. FULL-derived substitution is a privileged diagnostic intervention; it is not a field-deployable correction or a complete causal decomposition of observation effects.

![Controlled observation and descriptor intervention](figures/reference/Figure_09.png)

## Main contributions

- Paired observation and descriptor interventions expose a representation-sensitive error component at unchanged physical query points.
- FULL versus mixed-observation training and historical versus visible-local descriptors answer different questions within the same compact architecture.
- Field accuracy, relative high-stress localization and common-stress-threshold detection produce different performance rankings.
- Critical-region weighting reduces missed extreme reference area while increasing field error and false-positive area. The predeclared joint rule remains unsatisfied.

This is a bounded numerical methodological study, not a new network architecture or independent physical stress/fatigue validation.

## Repository structure

```text
scripts/             portable saved-result checks, tables, figures, safe restoration
results/reference/   original evaluated records and frozen experimental contracts
figures/reference/   19 exact manuscript figure assets, without the manuscript
figures/source/      source-based detailed feature diagram generator
tables/reference/    13 original scientific table matrices
reproducibility/     experiment/asset/file/claim/figure/table indexes and audits
experiments/         controlled observation, substitution, coverage and loss source
source/              unchanged historical geometry, FE, ML and evaluation source
geometry/ fea/       stage documentation and links to preserved native artifacts
models/ checkpoints/ architecture and checkpoint inventories
source/ tools/ release/ auxiliary/  preserved historical restoration infrastructure
tests/ docs/         contract tests, reproduction and rights documentation
```

Large arrays, model files and native FE outputs are release assets. The old release, tag, commit history, source paths and restoration tools are preserved. The new release reuses existing asset URLs and hashes rather than duplicating large native FE archives. `reproducibility/ASSET_INDEX.json` specifies cross-release dependencies. The unpublished full manuscript is not uploaded by this update; scientific figure/table assets and research code are provided separately.

## Original dataset and DOI

Christian Dänekas (2025), *Research Data on Fatigue Tests of As-Welded, Deep-Rolled, and HFMI-Treated Joints*, version 1.0, LUIS: [DOI 10.25835/0dojws6u](https://doi.org/10.25835/0dojws6u). The [publisher dataset page](https://data.uni-hannover.de/dataset/research-data-repository-deep-rolling) identifies **CC BY 4.0**. Attribution and redistribution conditions remain those of the source dataset. Raw scans are downloaded from the publisher, not mirrored here. This article uses thirteen processed as-welded S355 fronts from five documented parent groups C/E/G/H/X, with counts 3/1/5/2/2.

## Finite element reference methodology

Measured fronts are paired with an assumed planar rear and nominal 19 mm thickness. Isotropic linear elasticity uses assumed E = 210 GPa and ν = 0.30, with 100 MPa nominal tension along X. SOLID187 quadratic tetrahedra, consistent end-cap force/moment loading and rigid-motion gauges define a standardized truncated-domain problem. The reference T2 is tensile maximum-principal stress regularized by original-area-weighted averaging within a 1 mm same-face 3D chord neighborhood. Original T0 weights and point identities are retained.

The two-mesh M1–M2 gates are whole-field L2 ≤ 0.020, worst regional L2 ≤ 0.030, High95 IoU ≥ 0.800 and coverage ≥ 0.990. Independent saved-array recalculation recovers L2 **0.001721–0.006699**, maximum regional L2 **0.010349**, minimum High95 IoU **0.953628** and **13/13** qualified specimens. This establishes consistency for the defined T2 target, not asymptotic convergence of unregularized notch maxima.

## Machine learning architecture

SurfacePT has **7,228 parameters**, nineteen input channels, width24, one multiscale block, three sets of sixteen local neighbors and 4,096 visible context points. N1 uses FULL training; N2 uses mixed FULL/X50/X43 observations with historical descriptors; N3 retains mixed training with visible-local descriptors. N2-C/N3-C retain the corresponding architecture and sampling schedules with the previously completed critical-region-weighted objective. Five LOPO folds and both initialization seeds **20261021 / 20261022** are preserved. Constant, Ridge and five XGBoost models are retained; Constant/Ridge are FULL-only. G0/G1 are declared FULL-only geometric localization controls.

## Controlled experimental design and inventory

| Component | Saved inventory |
|---|---:|
| Canonical baseline/N1/N2/N3 comparison fields | 299 |
| F000–F111 descriptor-replacement fields | 832 |
| Fixed-width LEFT/HEIGHT_CENTER/RIGHT follow-up fields | 390 |
| Matched FULL reference subsets reused with the follow-up | 78 |
| Additional critical-loss fields | 312 |
| Total indexed saved field records | 1,911 |
| N1/N2/N3 neural checkpoints | 30 |
| Additional N2-C/N3-C checkpoints | 20 |
| XGBoost models | 5 |
| Joint evaluation comparisons | 26 |
| Current manuscript figures / tables | 19 / 13 |

The 468 fixed-width records comprise 390 frozen-checkpoint follow-up fields plus 78 matched FULL subsets; they are not 468 new forward-pass experiments. Fixed-width windows contain 861 original X columns (860 intervals), retain all Y, and share 17,955 query points. Original X50/X43 tile windows are boundary-clipped rather than recentered; HEIGHT/COLLAR are retrospective geometric proxies. See `EXPERIMENT_INDEX.csv` and the source-level indexes.

## Main numerical findings

| Measure | Verified result |
|---|---:|
| N1 whole-core FULL / X43 L2 | 0.1391 / 0.3330 |
| N2 FULL L2 / High95 IoU | 0.1740 / 0.5479 |
| N3 FULL L2 / High95 IoU | 0.1849 / 0.6011 |
| N1 FULL High95 IoU | 0.6498 |
| Matched FULL → LEFT native → LEFT FULL-ABC L2 | 0.1232 → 0.3997 → 0.1200 |
| N3-C FULL L2 / High95 IoU | 0.1965 / 0.6387 |
| N3 → N3-C FULL common-Q99 missed area | 96.01% → 62.16% |
| N3 → N3-C FULL false-positive/reference-area ratio | 0.154 → 1.027 |
| N3-C joint rule | 16/26; not satisfied |

N1 has the best FULL neural L2 and High95 IoU. N3's overlap advantage is relative to N2, with higher field/peak errors and adverse group-X outcomes. Percentile-defined overlap is distinct from crossing a common numerical stress threshold. Failed and unfavorable outcomes remain in the archive.

## Installation and quick start

Python 3.10 was used for the saved-result release checks. Install the pinned numerical/plotting dependencies; ANSYS and PyTorch are unnecessary for Level 1.

```console
git clone https://github.com/grhntkgz/weldstress-ai.git
cd weldstress-ai
git checkout manuscript-v1.0.0
python -m venv .venv
# Activate .venv using the command for your operating system.
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/download_artifacts.py
python scripts/verify_artifacts.py --data-root data/artifacts
```

Public downloads require no token. Paths are configurable with `--data-root`, `--downloads`, `--output-dir`, or `WELDSTRESS_DATA_ROOT`; no drive-letter layout is required by the new saved-result commands. Extraction rejects traversal/symlinks and refuses differing-file overwrites. Default Level 1 downloads include the needed historical prediction/factorial/model archives plus the four new data assets. `--full` additionally restores the large native/history archives; check disk space first. Each asset is below GitHub's [2 GiB release-file limit](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases); large binaries are excluded from ordinary Git commits.

## Level 1 — reproducing manuscript results

```console
python scripts/reproduce_results.py --data-root data/artifacts
python scripts/reproduce_localization.py --data-root data/artifacts
python scripts/reproduce_tables.py
python scripts/reproduce_figures.py
```

The first command independently reads saved predictions and original-ID FE arrays, recomputes source metrics, then averages sources within plate, plates equally and separately scored seeds. It also recalculates M1–M2 consistency and reconstructs the 26 criterion candidates/limits. The localization command independently checks rank-budget/common-threshold metrics and G0/G1 results. Table generation validates numeric cells against manuscript rounding before writing13 CSVs. Reference values are comparison checks, not substituted outputs. Any discrepancy makes the command fail.

Outputs are written under `results/reproduced/`, including source/plate/seed aggregates, audit CSVs and status JSON. `--skip-factorial` is an explicit quick check, not the complete verification. The complete workflow includes all 832 factorial fields.

## Reproducing figures and tables

```console
python scripts/reproduce_figures.py --figure 9
python scripts/reproduce_figures.py --redraw --data-root data/artifacts
python scripts/reproduce_tables.py --table 12
```

Default figure reproduction exports all 19 original PNGs byte for byte. The optional redraw regenerates17 diagrams/plots from saved numerical/geometric inputs, including the detailed query feature figure's original adapted generator. The executed-mesh composite (Figure1) and conceptual raster schematic (Figure6) remain explicitly declared original image assets. They are not claimed procedurally regenerated by that command. Redrawn PNG/PDF/SVG layouts can differ from manuscript PNGs while retaining the source values; the reference figures are unchanged. The per-figure index names inputs, code and reproduction mode. No full manuscript is needed to run these commands.

## Level 2 — full computational workflow

```console
python scripts/download_artifacts.py --full
python scripts/run_full_pipeline.py --plan
python scripts/run_full_pipeline.py --check --config reproducibility/FULL_PIPELINE.example.json
# After separately configuring a fresh writable workspace, dependencies and licensing:
python scripts/run_full_pipeline.py --execute --config your_full_pipeline.json
```

`docs/FULL_COMPUTATIONAL_WORKFLOW.md` traces raw scan acquisition → geometry → native M1/M2 FE → T2 mapping → features → training → inference → evaluation → figures/tables. Archived source/configurations/checkpoints and native results are supplied. The planner/preflight is executable; a fresh end-to-end computational run is **not certified**. Historical solver/CAD entry points retain path, environment and sealed-workspace dependencies; a user-provided configuration must resolve these in a fresh workspace. The controller never starts heavy computation by default and refuses missing commands or unconfigured licensing. This release task did not run Level 2, train models or launch ANSYS.

## Software, hardware and ANSYS requirements

Level 1 uses NumPy/pandas/SciPy/matplotlib/Pillow and streams saved fields. Reserve approximately2 GiB RAM, several GB for default restored inputs and additional plotting memory for the detailed 3D diagram. Download sizes and exact member sizes are listed in the manifests. Full native archives require tens of GB. The recorded training environment is CPU PyTorch 2.6.0; B2 uses XGBoost 3.0.2 and scikit-learn 1.6.1 (`requirements-ml.txt`). Full CAD/meshing/extraction additionally needs the original CAD/Gmsh/ANSYS environments. Native ANSYS 2023R1/MAPDL v231 execution requires a valid installation/license. No ANSYS executable or third-party software binary is redistributed.

## Data and code availability

Current source, results and new assets are versioned at `manuscript-v1.0.0`; native FE and earlier arrays/models remain pinned to `reproducibility-2026-10-24`. Cross-release hashes/URLs and member manifests make this dependency explicit. The original experimental dataset remains at its publisher DOI. The unpublished manuscript text is withheld from this update. Existing historical releases are preserved unchanged, including their previously published contents; preservation is not a claim that legacy archives contain no old manuscript material.

## Known limitations

The thirteen specimens/five groups were historically examined; LOPO separation does not establish fresh blind external validation. Two seeds and many vertices are not additional independent physical specimens. Targets are standardized linear-elastic, truncated-region, assumed-rear, 1 mm-regularized FE fields. Raw registration, notch-radius fidelity, artificial boundaries and physical stress accuracy are not independently resolved. No residual stresses, plasticity, crack growth or fatigue-life validation is included. Shared matched-width queries contain no reference Q99 exceedance. G0/G1 use FULL geometry and are not silently substituted as partial-observation controls. Level 1 numerical reproduction and artifact integrity are distinct from Level 2 recomputation and physical validation.

## Citation and license

Use [CITATION.cff](CITATION.cff) for this research archive and cite the original Dänekas dataset separately. No article DOI, journal or publication date is invented for the unpublished manuscript. Source dataset CC BY4.0 is not a blanket software license. This repository had no selected software LICENSE; none was imposed by this update. Existing [rights notices](RIGHTS_AND_RELEASE_STATUS.md) remain in force. See [licensing status/options](docs/LICENSING.md) and the reproduction report for the unresolved author license choice.
