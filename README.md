# Mechanical Relevance Assessment Framework (MRAF)

Research data, saved model outputs and assessment software accompanying **Beyond Stress Prediction Accuracy: Assessing Mechanical Relevance Learning in Deep Neural Networks Using High-Fidelity Scan-Derived Weld Models**. The associated manuscript is unpublished; this software/data release is not journal acceptance or experimental validation.

An accurate stress field for a starting component does not establish an accurate prediction of the stress change after a geometric modification. MRAF evaluates this distinction through six separate dimensions: geometric fidelity, absolute stress accuracy, mechanical relevance ranking, quantitative adaptability, observation robustness and critical-region reliability. It produces no aggregate relevance score or manually assigned regional importance weights.

## Versioned research release

- Current package: [manuscript-v2.0.0](https://github.com/grhntkgz/weldstress-ai/releases/tag/manuscript-v2.0.0). Start with `mraf/RELEASE_ASSETS.json` and `mraf/FILE_MANIFEST_SHA256.json`. The small protocol/supplement/reuse ZIP has its own `mraf/PROTOCOL_PACKAGE_MEMBERS.json` member manifest.
- [Assessment protocol](MRAF_Assessment_Protocol.md), [saved-field workflow](REPRODUCIBILITY.md), [provenance](DATA_PROVENANCE.md), [environment](ENVIRONMENT.md), [rights](LICENSE.md).
- [Previous manuscript package](https://github.com/grhntkgz/weldstress-ai/releases/tag/manuscript-v1.0.0) and [earlier archive](https://github.com/grhntkgz/weldstress-ai/releases/tag/reproducibility-2026-10-24) remain available unchanged. Their older model labels and counts describe distinct experiments. Old root documentation is retained under `docs/archive/`.

The v2 assets contain saved FE fields, signed physical responses, model inputs, prediction fields, frozen checkpoints, source code, numerical verification records, complete supplementary CSVs, figures and provenance. Native ANSYS DB/RST files are grouped into separate assets. Unchanged earlier inputs are bound to exact archive members and SHA-256 values in the manifest, rather than silently duplicated.

## Scope of the evidence

The archive preserves eight C02 solutions, fourteen region-agnostic solutions, 92 observation fields, 96 physical prediction fields, 114 canonical bounded-learning predictions and six bounded-learning checkpoints. Historical checkpoints and baseline inputs have explicit dependency bindings. These are repeated evaluations, not independent specimen counts. The selected later family has six interventions on three previously examined sources, all on the left side with one sign/amplitude/radius.

The diagnostic findings include 22/24 correct regional rankings alongside 0/96 response-error passes and 0/16 held-out joint B3/B4 passes. Global improvement can coexist with poorer critical-region accuracy. Template-domain failures and adverse model results remain included. No successful generalizable mechanical-adaptability method is claimed.

## Reuse

For saved-field metric assessment, use `python mraf/tools/mraf_saved_fields.py --input your_fields.npz --output assessment.json`. The exact required arrays and numerical-screen inputs are documented in REPRODUCIBILITY.md. This operation performs no FE solve or model inference. Source modules for the original full workflow are archived separately and retain their original path assumptions; a clean end-to-end solver/training rerun is not certified by this release.

The source geometry is Christian Dänekas's Hannover dataset, DOI [10.25835/0dojws6u](https://doi.org/10.25835/0dojws6u), version 1.0, CC BY 4.0. It is processed, aligned and smoothed measurement-derived geometry. The rear and other FE assumptions are identified in the protocol. Aalborg exploratory data are not the source of the core study.

No release DOI has been minted. See `mraf/zenodo/` for prepared metadata and author activation steps. Public access does not itself grant a software license: see LICENSE.md.
