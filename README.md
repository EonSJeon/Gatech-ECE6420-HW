# ECE6420 — Circuit Simulation Homework

Cadence/Spectre simulation projects for Georgia Tech ECE6420 Wireless IC Design.

| Project | Circuit | Main deliverables |
| --- | --- | --- |
| [HW05](HW05/README.md) | Common-gate LNA and cascaded amplifier | [Overview notebook](HW05/notebooks/00_overview.ipynb), [plots](HW05/results/figures/), reference/generated netlists, numerical results |
| [HW09](HW09/README.md) | Single-balanced active and passive mixers | [Report PDF](HW09/output/pdf/HW09_mixer_design_report.pdf), [LaTeX source](HW09/overleaf/report.tex), [Cadence review notebook](HW09/notebooks/01_cadence_gui_review.ipynb), Virtuoso schematics, ADE states and exported plots |

Each homework folder contains its assignment, source files, setup instructions, measured results and validation tools. The HW09 report has continuous discussion first, followed by the schematic sheets and grouped plots. The original assignments remain alongside the solutions.

## Review saved results

Install the requirements for the homework you want to review in a local Python environment:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r HW05/requirements.txt -r HW09/requirements.txt
python HW05/tools/setup_local_kernel.py
```

Open a notebook locally and select **ECE6420 (Local)**. For HW05, set `EXECUTION_MODE = "review"` to display saved numerical data without running Spectre. For HW09, the Cadence review notebook displays the existing schematic and ViVA exports; it does not launch a new simulation.

The HW09 report can be read directly as a PDF or compiled from `HW09/overleaf/report.tex` with pdfLaTeX and the supplied IEEE conference class. Its figures are included in the source folder.

## Run simulations

Rerunning the experiments requires access to Cadence/Spectre, the course process models and a licensed school server. Configure your own SSH alias or private `.remote.env` using each homework's `tools/remote.env.example`; see the corresponding README for the workflow. Process models, credentials, virtual environments and raw simulator working directories are not distributed. The saved numerical results and report assets are included for offline review.

## Verification

From the repository root, with the requirements installed:

```sh
python -m unittest discover -s HW05/tests -v
python -m unittest discover -s HW09/tests -v
```

These tests validate the workflows and result handling without starting a simulator. They also run from a clean checkout. Assignment-specific measurement caveats are documented in each project's README.

The full `python HW09/tools/build_cadence_tex.py --check-only` provenance audit additionally needs the original raw simulator run files under `HW09/simulation/`. Those files remain in the local homework workspace and are excluded from Git. The repository includes the exported plots, compressed numerical traces, source checksums and completed audit records for offline review.
