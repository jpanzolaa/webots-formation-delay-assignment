# Movie 1 · Delay assignment and gain scheduling

[Download Movie 1](https://raw.githubusercontent.com/jpanzolaa/webots-formation-delay-assignment/v1.1.0/movie/Movie1.mp4) · English · 03:07 · silent · 1280 × 720 · 25 fps · H.264

**Paper authors** — John Petearson Anzola Anzola and Alexander Jimenez-Triana

The movie illustrates the [archived study](https://doi.org/10.5281/zenodo.25614193). The reference clip used to guide presentation is not included. Introductory geometry changes are schematic. The comparative animations use numerical trajectories. They are top-down visualisations rather than camera recordings. The model clock advances at variable speed. Translation and orientation are removed from the shape error. The viewport follows the centroid and changes scale, so apparent screen speeds cannot quantify effort. Error bars show individual aligned residuals, capped at 10 model units. The logarithmic graph displays errors below 0.1% at the lower edge.

| Time | Content | Evidence |
|---|---|---|
| 00:00 | Title and target shapes | Wedge, circle and grid templates |
| 00:08 | Success rule | Final 60 s below 1% of initial aligned root mean square error |
| 00:19 | Directed delay matrices | Seed 82002, 10 agents, bound 50 s |
| 00:32 | Random and sorted layouts, 50 s | Same start and delays, model time 0–3000 s |
| 00:58 | Same layouts, 55 s | Same start, model time 0–6000 s |
| 01:24 | Monte Carlo | 1200 cases per point, repeated windows of the same trajectories |
| 01:39 | Local spectrum | 1920 reference models, small teams only, partial eigensolver |
| 01:53 | Local and predictive control | 20-agent circle, seed 82001, random assignment, 55 s |
| 02:11 | Static test | 14,400 trajectories per policy |
| 02:24 | Motorised wedge | First 500 model seconds of 1500, seed 94001, 30 s, reference feedback |
| 02:45 | Matched software and wheel trials | Four starts per team size and four policies |
| 02:57 | Scope and access | Code and data DOI |

## Rebuild the movie

Use a working copy and run the following from the movie directory on Windows with the repository Python dependencies, Pillow, FFmpeg with libx264, Segoe UI and Consolas installed. Fonts are not distributed. Files are written in this directory.

    python replay.py
    python run_sim.py
    python finish.py

The first command recomputes kinematic paths from the original initial states, target coordinates and link matrices in revision2/datos. It checks the three observation windows against long.csv and the circle settling times and integrated errors against revision/datos/static.csv. The code reads the two recorded wheel pose arrays in datos. Each has 3001 samples of complex tracking points and heading vectors. The other commands render the comparison clips, then the remaining sections and final MP4. Review the results before use.

For optional Webots recapture, copy the two ruedas worlds from revision2/worlds into movie/worlds and the launcher revision2/wheels.ps1 into movie. Run the launcher for sizes 5 and 10 individually. This records the first reference trial only and overwrites the pose logs. The added recording controller retains the original motor commands. Dynamics can vary with simulator and machine. The archived trial data remain the source of aggregate results. The two recaptures agree with the archived success classifications and terminal relative errors to within 0.000001.
