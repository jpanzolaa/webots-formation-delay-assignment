# Supplementary Movie 2

[Movie 2](Movie2.mp4) · [Outcomes](outcomes.csv) · [Caption](Movie2_caption.txt)

John Petearson Anzola Anzola and Alexander Jimenez-Triana. Project ING-63-26.

Two Webots Camera devices capture the scene during each motor simulation. A moving overview tilts from near vertical to oblique, and a second camera follows R0. The grid texture, white front stripes and orange identifier are visual aids. Robot dimensions and motor limits follow the wheel study. The studio supervisor reads poses to frame the cameras and sends no motor commands. The capture step is 32 ms, corresponding to 0.5 model seconds. Each camera provides 600 frames per run. Motion covers the first 300 model seconds. The image freezes for six seconds as the panel reports the full 1500 model seconds. The log plot is clipped below 0.01%. Contacts are cumulative robot samples with at least one contact above 5 mm. Saturation counts scaled command pairs divided by issued pairs across all robots.

| Start | Scene |
|---|---|
| 00:00 | Study and reading guide |
| 00:24 | Five robots, reference |
| 00:50 | Local statistics |
| 01:16 | Damped prediction |
| 01:42 | Grouped assignment, reference |
| 02:08 | Ten robots, wedge |
| 02:34 | Circle |
| 03:00 | Rectangular grid |
| 03:26 | Full records and archive |

## Verification

Run `python verify.py` in movie2 with NumPy. The script recomputes the rigidly aligned error from all robot tracking points and checks the outcomes. Each datos/runN_J_I.npy has 3001 rows with model time, x and y in model units, normalised RMS (fraction), cumulative elevated contact samples and cumulative saturated commands. J indexes planN.json from zero and I identifies the robot. The plans specify seed, target, delay bound, feedback and assignment (0 random, 1 grouped). These deliberately selected new simulations illustrate successes and misses. They are excluded from statistical analyses. Seeded physics can vary with execution order, simulator and hardware.

## Optional recapture

Work on a copy because rerunning overwrites the local logs and MP4. Use Windows, Webots R2027a, Python with NumPy and Pillow, FFmpeg on PATH and Segoe UI. From movie2, run the commands below sequentially. The included worlds are ready to open. Running generar.py first regenerates them. Configure Webots to use the Python interpreter with NumPy. Allow temporary space for camera streams under the system temporary folder timcam.

    ./wheels.ps1 5
    ./wheels.ps1 10
    python film.py
    python verify.py

The final video is silent H.264, 1920 × 1080 at 30 fps. The native camera streams are 1080 × 810 and 640 × 360. The archive includes the composite, telemetry and recapture code. Intermediate camera files are generated locally.
