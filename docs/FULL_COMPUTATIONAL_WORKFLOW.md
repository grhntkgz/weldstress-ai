# Full computational workflow and verified limits

Level 1 is implemented by the portable saved-artifact commands in README. Level 2 is a different scope: producing geometry, native reference fields, trained weights and predictions again. This release preserves source/configurations/intermediates for that scope, but does not certify a clean end-to-end run.

## Stage catalog

1. Acquire original processed/raw scans and metadata at DOI 10.25835/0dojws6u. Preserve original files, IDs, source citation and CC BY4.0 notices. Raw-to-processed registration uncertainty remains unresolved.
2. Use archived geometry/feature source and frozen source registries. Preserve thirteen specimens, five groups, exact coordinates/triangles/T0 and query/core memberships. These are not independent new scan measurements.
3. Restore native FE source and dependencies. C02, G08/X10 and the later ten-specimen expansion have distinct historical construction controllers. `source/WeldStressAI_V1_Expansion_PhaseR8E11R1/src/campaign_e11r1.py` shows the sequential CAD/schema/M1/M2/native/seal/solve/recovery sequence. Earlier C02 and G08/X10 sources remain alongside it. Native inputs, databases, results and mesh-pair arrays remain in the legacy assets, including the repository's original C02 auxiliary ZIP. No ANSYS program is included.
4. Preserve the standardized BVP, measured front/assumed rear, nominal thickness, material assumptions, nominal100MPa loading, rigid gauges, SOLID187 and T0 source mapping. Recover native stresses, apply the frozen tensile-principal 1mm T2 operator, then evaluate the original mesh gates. Two meshes do not validate physical notch stress.
5. Restore original contexts and feature construction. N1/N2 historical and N3 visible-local descriptors retain nineteen channels. Do not substitute unseen FULL information in deployable partial-observation inference; ABC substitution is a diagnostic.
6. Use original LOPO splits, both seeds,80epochs and final-epoch checkpoint selection. Original N1/N2/N3 training source/configurations are retained; the completed critical protocol preserves matched initialization/sampling and fixed loss constants. Do not tune with historically examined heldout groups and relabel it blind validation.
7. Use the source's inference target-access guards and recorded context/query schedules. Canonical,832 factorial,390 follow-up and312 critical fields are already supplied; Level 1 reads them without executing models.
8. Evaluate original source weights and separately scored seeds, equal-weight parent-plate means, percentile and common-threshold metrics, geometry controls and all 26 joint comparisons. Generate current tables/figures with the new portable scripts.

## Safe commands

```console
python scripts/download_artifacts.py --full
python scripts/run_full_pipeline.py --plan
python scripts/run_full_pipeline.py --check --config reproducibility/FULL_PIPELINE.example.json
```

The example check intentionally exits2 with `PREFLIGHT_BLOCKED`: no fresh compute workspace, executable/licensing or path/seal remapping is silently invented. This is a documented limitation, not a successful full-run claim. `--plan` is the executable source catalog, not a solver.

A separately configured `--execute --config your_full_pipeline.json` invokes an explicit per-stage command list only after the preflight passes. Configuration fields require a new writable workspace, unchanged scientific contracts, resolved historical paths/seals and an installed ANSYS executable for the native stage. The runner refuses to treat the immutable repository or restored artifact folder as its compute workspace. It does not rewrite old protocols, delete completion receipts, bypass target-access guards, select new hyperparameters or fabricate results.

The archived historical source has stage-relative sibling dependencies and some drive-letter/environment assumptions. The new Level 1 commands replace these with relative/configurable paths; the archived Level 2 source remains available unchanged for provenance. CAD/Gmsh versions, native ANSYS 2023R1/v231 installation and licenses must be configured by a reproducing user. CPU PyTorch 2.6.0, NumPy 2.2.6, scikit-learn 1.6.1 and XGBoost 3.0.2 are recorded for the ML stages. No fresh geometry/FE/training/inference was run during this release. Bitwise retraining and raw-registration/physical stress accuracy are not certified.
