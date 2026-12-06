# Environment and execution scope

The bounded B0-B4/XYZ campaign used Python, NumPy/SciPy and deterministic CPU PyTorch 1.13.1+cpu; saved canonical evaluation used float64 values and unchanged frozen weights. Earlier study environments are separately recorded and must not be conflated with this campaign. Native mechanical files were generated with ANSYS 2023 R1. Source manifests retain exact environment qualification records.

The portable saved-field assessment tool requires Python 3.10+ and NumPy. The original plotting code additionally needs Matplotlib/SciPy. DOCX assembly uses python-docx/lxml; native Word rendering in the author environment is not a dependency for metric inspection. No GPU, ANSYS or PyTorch is needed for saved-field assessment.

The archival scripts mirror the `welding/` logical tree inside the release ZIPs. Many original scripts contain E:/welding paths and relative stage roots. Restore the documented logical layout on a suitable drive or deliberately configure the path constants; do not blindly execute research orchestration scripts. Their archived training/solve release flags are historical records, not new authorization or a turnkey portable pipeline. This release tests saved-field reuse and manifest integrity, not fresh training or end-to-end FE reproduction.
