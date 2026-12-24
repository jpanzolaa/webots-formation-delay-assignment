# Delay assignment and multi-robot formation control

[![Verify results](https://github.com/jpanzolaa/webots-formation-delay-assignment/actions/workflows/verify.yml/badge.svg)](https://github.com/jpanzolaa/webots-formation-delay-assignment/actions/workflows/verify.yml)

Research companion for **Delay assignment and gain scheduling in multi-robot formation control with relative position measurements**. This repository contains simulation sources, Webots worlds, random seeds, delay matrices, trial-level results, spectral calculations and scripts to reconstruct the five tables and three figures in English and Spanish.

## Supplementary Movie 2

[Download the second MP4](https://raw.githubusercontent.com/jpanzolaa/webots-formation-delay-assignment/v1.2.0/movie2/Movie2.mp4) · [Chapters, verification and recapture](movie2/README.md)

Two cameras in Webots show seven illustrative differential-drive runs with synchronised telemetry. These additional simulations are separate from the published analysis dataset.

## Supplementary Movie 1

[Download the MP4](https://raw.githubusercontent.com/jpanzolaa/webots-formation-delay-assignment/v1.1.0/movie/Movie1.mp4) · [Chapters and reproduction notes](movie/README.md) · [Original study archive](https://doi.org/10.5281/zenodo.25614193)

The 3 minute 7 second video compares receiver assignments, settling windows, local modes, controller effort and differential-drive outcomes. Release v1.1.0 adds the movie and its replay files. The cited v1.0.1 results remain unchanged.

## Review the results without Webots

Use the [versioned source archive](https://github.com/jpanzolaa/webots-formation-delay-assignment/archive/refs/tags/v1.0.1.zip) or clone the release. Python 3.12 is recommended. From the repository root on Linux or macOS run

    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements.txt
    python reproduce.py

In Windows PowerShell run

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe reproduce.py

The verifier checks SHA-256 hashes, computes the tables from trial records, checks selected reported values and regenerates plots under output/Figures and output/Figuras. The last line should begin with PASS. The automated [verification workflow](https://github.com/jpanzolaa/webots-formation-delay-assignment/actions/workflows/verify.yml) also publishes a downloadable output artifact for each successful run. These checks use recorded data. They do not simulate new robots.

| Manuscript result | Input files | Generated output |
|---|---|---|
| Selected policies and test means | etapa3/datos/validation.csv and test.csv | table1.csv and table2.csv |
| Assignment comparison | revision/datos/static.csv and reverse.csv | table3.csv |
| Paired gain corrections with 95% intervals | revision2/datos/mechanism.csv | table4.csv |
| Paired 55 s motor trials | revision/datos/pilot*.csv, wheels*.csv and wheelpair.csv | table5.csv |
| Figures 1, 2 and 3 | test.csv, long.csv, spectral.csv and extended.csv | by_delay.csv, horizon_summary.csv, joined.csv and six PNG files |
| New 30 s motor trials | revision2/datos/w*_agent*.csv | motor_trials.csv |

Table cells use unrounded values. Success in table3.csv is a fraction. In horizon_summary.csv it is a percentage. At a 50 s bound the random and sorted layouts yielded 1071 and 29 successes out of 1200 at 1500 s, then 1200 each at 6000 s. At a 55 s bound the long window yielded 1150 and 31 successes. The spectral comparison contains 1920 local models. The 160 estimated radii above one all correspond to missed deadlines. Near-unit estimates require care.

## Regenerate spectra from matrices

From the root, run these commands on a working copy. They replace the archived spectral CSVs. The final command skips archive hashes and exact publication-value checks for newly computed data.

    python revision2/spectral.py
    python revision2/extend.py
    python reproduce.py --new-data

The linearisation is local to the fixed-gain reference. Its partial eigensolver provides estimates, with eight dense cross-checks. See [methods and data dictionary](METHODS.md).

## Repeat the Webots experiments

Use a second copy to preserve the recorded files. The launchers target Windows with Webots R2027a installed under Program Files. Put the active Python environment first in PATH, install the analysis dependencies and run python -m pip install ziglang==0.13.0 for the C kernels. Inspect the Webots Python preference and executable path if your installation differs. Run one launcher at a time and wait for Webots to close. A complete rerun is computationally intensive.

* etapa2 covers the generalisation sweep. Run simular.ps1 in that directory.
* etapa3 covers tuning, test and prediction controls. Run simular.ps1 followed by matched.ps1.
* revision covers the first follow-up. Run simular.ps1, extra.ps1, packets.ps1, pilot.ps1 5, pilot.ps1 10, wheels.ps1 5 and wheels.ps1 10 from that directory. Run audit.py and validate.py for its additional analyses.
* revision2 covers horizon extension, threshold assignment, sender permutations, spectral analysis and instrumented wheels. Follow [METHODS.md](METHODS.md) in order. Rebuild figures and tables from the root using python reproduce.py --new-data. Compare against the output from a pristine copy.

Controller calculations in batches are kinematic evaluations. Only the separate motorised worlds simulate physical joints and contacts. The three nested observation windows share trajectories. Do not count them as independent trials. Motor contact trajectories may vary with platform and simulator version. The study used Python 3.12.14, NumPy 2.3.5, pandas 3.0.1, SciPy 1.18.1 and Matplotlib 3.11.2. The requirements file allows compatible analysis versions for reviewers.

## Verificación en español

Descargue la versión v1.0.1 y ejecute las instrucciones de Python anteriores en la carpeta raíz. No necesita Webots para revisar los datos registrados. Las tablas y la comprobación numérica quedan en output y las figuras en español en output/Figuras. Para repetir las simulaciones use una segunda copia, ya que los controladores escriben en las carpetas de datos.

## Citation and reuse

Version 1.0.1 adds explicit reuse terms and citation metadata. The simulation code and archived results are unchanged from v1.0.0. Use [CITATION.cff](CITATION.cff) for citation details.

* Software and technical documentation — [MIT](LICENSE).
* Experimental data, tables and figures — [CC BY 4.0](LICENSE-DATA.txt).

See [REUSE.md](REUSE.md) for attribution, scope and Spanish guidance. The Zenodo metadata uses the general open category to describe a package containing separately licensed materials.
