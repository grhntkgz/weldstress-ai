# Reproducibility

## Download and identify inputs

Use [the v2 release](https://github.com/grhntkgz/weldstress-ai/releases/tag/manuscript-v2.0.0) and `mraf/RELEASE_ASSETS.json`. Verify archive SHA-256 before extraction, and research/native member SHA-256 against `mraf/FILE_MANIFEST_SHA256.json`. Use `mraf/PROTOCOL_PACKAGE_MEMBERS.json` for the small protocol/supplement/reuse ZIP. For `prior_public_dependencies`, download the exact named earlier asset, verify its asset hash, then extract the exact member and verify its file hash. Similar names are insufficient. Do not load untrusted checkpoint pickle files.

The research ZIP mirrors original project-relative paths under `welding/`. Native DB/RST archives are optional for table/prediction inspection but necessary for independent native-result inspection. Supplementary CSVs retain complete precision and all adverse rows. Forty-four DB/RST files bind the 22 newly relevant FE cases; separately bound baseline dependencies are also included or referenced.

## Install the saved-field assessor

From the checked-out repository root, create an isolated environment:

```text
python -m venv .venv
```

On Windows:

```text
.venv\Scripts\python -m pip install numpy==2.2.6
.venv\Scripts\python mraf/tools/mraf_saved_fields.py --input mraf/examples/saved_C02_B0_SITE0_primary.npz --output assessment.json
```

On Linux/macOS, use `.venv/bin/python` in both commands. NumPy 2.2.6 is the version used for the clean saved-field CLI check. This installation is sufficient for saved-field assessment; it does not install ANSYS or a training environment.

The output JSON contains the declared regularization, query count, absolute-field metrics, available response metrics and the endpoints that remain unassessed. Compare the example with `mraf/examples/expected_assessment.json`, allowing the recorded 1e-12 floating-point tolerance. A metric table is not an overall MRAF qualification.

## Assess compatible saved fields

`mraf/tools/mraf_saved_fields.py` extracts the unchanged verified metric functions from the original bounded scoring implementation. It validates array shape, finite values, positive areas, unique identities and required masks. Supply an NPZ with one common material-point order:

- `source_ids` (unique), `original_T0` (positive mm²), `baseline_FE_MPa`, `baseline_prediction_MPa`, `High95`, `Q99` (original frozen boolean masks).
- For physical response: `delta_FE_MPa`, `delta_prediction_MPa`, `resolved_sign_mask`, scalar `FE_screen_norm`, scalar `software_screen_MPa`.
- `regularization` must identify the already constructed target (primary material-patch T2 or secondary current-distance T2). The scorer does not construct, interpolate or silently replace T2.

Run `python mraf/tools/mraf_saved_fields.py --input your_fields.npz --output assessment.json`.

This adapter reports the original absolute metrics and, when supplied, signed-response metrics. It does not infer missing FE fields, synthesize masks, fill uncovered domains, or award an overall MRAF pass. D1 geometry qualification, D3 eligible paired ranking, D5 matched observation comparison, uncertainty qualification and comparative D6 guards require the additional inputs/procedures in MRAF_Assessment_Protocol.md. Invalid or absent mandatory evidence remains not testable.

The example in `mraf/examples/` is assembled exclusively from already saved B0 C02/Site0 M2 fields. Its provenance binds every original file. A smoke check compares the adapter's output with the same archived functions without solver/model calls. It verifies software wiring, not new scientific performance.

## Original workflow and limits

The release supplies actual source modules for model construction, training, inference, metric evaluation, mechanical recovery, figures and tables, with frozen configurations/checkpoints and input bindings. Those archival workflows are not executed in this release. Their absolute path assumptions require configuration. Licensed ANSYS, the exact original runtime and external dataset access are separate requirements. Old fixed padding/template failures are retained as adverse historical results and must not be reused as qualified complete-domain responses.

Read MRAF_Assessment_Protocol.md before interpreting a metric. Whole-field accuracy cannot compensate for an unresolved signed response or critical-region failure. No complete fresh FE/training/inference reproduction or physical validation is claimed.
