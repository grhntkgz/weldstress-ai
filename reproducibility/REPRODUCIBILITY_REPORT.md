# Reproducibility report

## Release scope

The current integrated article contains19 figures and13 scientific tables. The new release supplements the preserved `reproducibility-2026-10-24` assets with completed fixed-width/critical-loss experiments, geometry controls, completed-training provenance and portable saved-result workflows. No new FE solve, model training, model inference, parameter search or optimization is performed while producing this release.

The current unpublished manuscript is not part of the Git payload or the new release assets. Scientific table matrices, figure assets and their code/data provenance are supplied separately. Existing historical releases/history remain unchanged and can contain earlier article material published before this update; preservation is not a claim of its absence.

## Verified numerical reproduction

The portable saved-field calculation independently scored **1,911** indexed saved field records:299 canonical,832 factorial,468 fixed-width records (390 follow-up plus78 matched FULL subsets) and312 critical fields. Original point IDs/XYZ/T0 and source-weighted errors/percentiles were matched before aggregation. Sources are averaged within plate, five plates equally and separately scored seeds last.

**4,598 numerical checks passed** with no discrepancy, including independently recalculated M1/M2 fields for all 13 specimens and seed-based reconstruction of the 26 joint criterion candidates/limits. The exact outputs are in NUMERICAL_INTEGRITY_AUDIT.csv. The headline sequence is0.1232→0.3997→0.1200. N1 FULL/X43 L2 is0.1391/0.3330; N2 FULL is0.1740/0.5479 L2/High95; N3 FULL is0.1849/0.6011; N3-C FULL is0.1965/0.6387. Common-Q99 misses change96.01%→62.16%; the joint rule remains16/26 and unsatisfied. Mesh consistency recovers whole-field L2 0.001721–0.006699, worst regional0.010349, minimum High95 IoU0.953628 and13/13 accepted sources.

An independent rank/common-threshold/G0/G1 calculation recovered1,196 rank rows,897 common-threshold rows and78 geometry-control rows. **15,064 scalar checks passed**. All13 current scientific tables were generated from recorded evaluations or recomputed aggregates, with **435 numeric cells** checked against manuscript rounding. Expected values are checks, not replacement calculation outputs. Initial engineering attempts exposed deterministic-seed label and path/CSV-dtype handling bugs in the new wrappers; these were corrected without changing source arrays, expected scientific results or scientific algorithms. Final checks have zero discrepancy.

## Figures and procedural scope

All19 exact manuscript PNG assets are independently hashed and exported without a manuscript document. The optional redraw provides17 data/diagram recipes, including the source-based detailed G07 query feature generator. Figure1 remains the original executed-mesh composite and Figure6 remains the original conceptual raster schematic. Their exact asset restoration is supported; complete procedural regeneration of those two composites is not claimed by the new redraw command. Redrawn renderings can differ visually while preserving source numerical/geometric values. The original figure PNGs are unchanged. Per-figure/table indexes specify inputs, commands and source modes.

## Inventories and preservation

The final checkpoint index lists50 neural final weights (N1/N2/N3:30; N2-C/N3-C:20) and5 XGBoost models. No intermediate optimizer recovery file is counted as another trained final model. The new four assets contain991 source/member files: completed prediction/window/checkpoint data, exact saved FE comparison/triangles,13 original G1 score/contour arrays and100 completed-fit initialization/completion/history/query-membership records. Human-readable training receipt paths are normalized and local user directory names removed; scientific values, query arrays and final model bytes are preserved. Source and published hashes are distinguished where representation changes.

The earlier tag, branch history, native M1/M2 archives,30 earlier neural weights,5 boosting models and299/832 original field archives are reused through explicit hashes/URLs. No large native file is needlessly uploaded twice. MANIFEST_SHA256.csv covers repository payloads and selected old/new scientific archive members; ASSET_INDEX.json separately seals the archives themselves. A manifest omits its own hash to avoid self-reference. A verification command reports unrequested/unrestored legacy members separately and does not call them reverified.

## Execution levels

Level 1 commands are portable and require no ANSYS/PyTorch. Dependencies are pinned and the actual fresh numerical environment is recorded in LEVEL1_ENVIRONMENT_LOCK.txt. Contract tests cover the original weighted-quantile convention, stable ID tie-breaking, degenerate constant High95 behavior, safe archive paths and the closed field/model/figure/table inventories.

Level 2 source/configurations/native records are archived, but a new end-to-end geometry/FE/training/inference campaign is intentionally not run. Historical CAD/license/path/seal dependencies remain in the original compute source. `run_full_pipeline.py --plan` is executable and safe; the example `--check` intentionally reports PREFLIGHT_BLOCKED until a fresh writable workspace and actual commands/licensing are configured. A blocked example preflight is not represented as a successful native run. See docs/FULL_COMPUTATIONAL_WORKFLOW.md. The final postpublication clean-clone/download/readback receipt is recorded separately in the local GITHUB_RELEASE_FINAL_REPORT.md and release verification asset where supplied; a local preparation audit is not itself proof of remote publication.

## License and scientific validity

Publisher metadata checked 1 December 2026 identifies original dataset DOI 10.25835/0dojws6u, version 1.0, Christian Dänekas, CC BY 4.0. Raw scans are not mirrored. No software LICENSE existed and no new blanket license is imposed; existing rights notices remain. CITATION.cff supplies current title/authors/ORCIDs and no invented article DOI/journal/publication date. No unpublished complete manuscript, credential, private configuration, virtual environment or proprietary ANSYS program is included in the new payload.

Numerical/byte reproducibility does not establish fresh blind generalization or physical stress/fatigue validation. The historically examined five-group cohort, standardized elastic/truncated/assumed-rear model, regularized T2 definition, proxy toe/coverage labels, common-query support and unsuccessful critical-loss joint rule remain explicit.
