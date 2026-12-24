# Supplementary methods and replication guide

## New Webots experiments

Webots R2027a on Windows with Python 3.12, NumPy 2.3.5, pandas 3.0.1, SciPy 1.18.1 and ziglang 0.13.0. The controllers integrate ideal models in batches and synchronise one representative with the Webots scene. Each motorised world instead runs separate robot controllers. Work on a copy because the launchers overwrite the corresponding CSVs. Set the Webots installation directory and Python PATH in the launchers for another machine. The binaries were omitted from the distribution and compile on first use.

From revision2 run the following commands individually and let each finish.

    .\simular.ps1
    .\gains.ps1
    .\drive.ps1
    .\wheels.ps1 5
    .\wheels.ps1 10
    python spectral.py
    python extend.py
    python checks.py
    python analyze.py

The spectral scripts use the saved templates and matrices from simular.ps1. The dense cross-check uses the first seed with the wedge and D of 50, both sizes and all four layouts. The solver uses constant history shifts with a memory of ceil(maximum realised age / 0.5). Its reported radius is an estimate from a partial spectrum. Residuals use unit eigenvectors. Finite differences use a central step of 1e-5. No neutral angular mode is discarded at individual lags. Only three constant-history rigid modes are removed.

## Data dictionary and provenance

* long.csv contains 19,200 trajectories and 57,600 rows. H is the nested observation horizon. Columns t1, t05, t2 and tabs give the first sample after the last excursion at relative tolerances of 1%, 0.5%, 2% and an absolute RMS tolerance of 0.1. H + 0.5 means outside at the last sample. Require time at most H minus 60. The final ratio is end. The companion NPZ files preserve the exact arrays.
* mechanism.csv contains 28,800 trajectories using seeds 92001–92100. local, perm and norm denote own, permuted and rescaled permuted thresholds. The permutation uses the stream [seed,N,31]. J uses the original area weight of two. Intervals resample whole seeds 10,000 times. Table 4 uses gain_effect.csv. One random permutation per size and seed allows fixed points.
* senders.csv contains 4,800 runs for four extra row shuffles. The first shuffle is already in long.csv. The new permutations use [seed,N,74,r] for r from 2 to 5. The shared diagonal is zero.
* spectral.csv and extended.csv contain 640 and 1280 linearisations, respectively. These are numerical calculations outside Webots, not new trajectories. joined.csv joins the 6000 s data. horizon_summary.csv and joined.csv supply Figures 2 and 3. Estimated radii are not formal numerical enclosures.
* drive.csv contains 96 software runs. The four accepted starts per size are the first seeds at or above 94001 with axle distances of at least 0.21 m. A 1 mm Gaussian perturbation per axis is generated independently at each receiver using [seed,N,receiver,17]. Each policy sees the same noise sequence, added after any extrapolation. The noisy differential model integrates the exact constant-speed circular arc and adds the displacement of the forward tracking point. Motors are jointly scaled to 30 rad/s.
* wN_agentJ.csv files contain 240 robot logs for 32 motorised trials. Never count rows as independent trials. contact_steps counts samples with at least one reported contact point above 5 mm including descendants. It is a proxy, not a count of collisions. rmse is the RMS one-step discrepancy in metres against the unconstrained command. init is in model units. Saturation is the fraction of steps limited per robot. The platform uses a 16 ms physics step and two physics steps per sample. Saturation and contacts are descriptive. The Latin rotation balances position in the order but not every predecessor. Noise and delay differ from the historical 55 s pilot.
* checks.py tests command timing and checks the archived arrays. analyze.py uses ../revision/datos/static.csv for the 9600 matching runs. Earlier source files and results are kept separately. See the repository README for earlier stages.

## Selection and historical results

Training used 12 candidates per family. The local grid crossed thresholds 15, 18, 21 and 24 s with weights 0.25, 0.5 and 1. Fixed gain was k/(1000N) for k in {8,10,11,12,13,14,15,16,18,20,25,30}. Mean and linear rules used even thresholds 12–34 and 10–32 s respectively. Damped prediction crossed thresholds 16, 20, 24 and 28 s with decay times 8, 16 and 32 s. Tables 1 and 2 use etapa3/datos validation and test results, Figure 1 uses the original static test summary. Table 3 comes from revision/datos/table6.csv and Table 5 from revision/datos/paired.csv.  The historical simulation sets were not all rerun. Their legacy handling of zero correlation remains documented in the text.

