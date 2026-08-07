# Automated Machine Control with Data Calibration

Simulates an automated positioning machine (e.g. a gantry/stage) that
executes structured movement instructions, calibrates itself against known
reference points to cancel out mechanical offset/scale error, and verifies
accuracy and repeatability across repeated test runs.

## How it works

1. **Structured Instructions** (`instructions.py`) — Parses a simple
   command language:
   ```
   HOME
   CALIBRATE X0 Y0
   MOVE X50 Y50
   ```
2. **Simulated Machine** (`machine.py`) — Represents a real, imperfect
   machine: every move has a small fixed offset, a scale error, and random
   noise (vibration/backlash) — the kind of imprecision real hardware has.
3. **Calibration** (`calibration.py`) — Sends the machine to known
   reference (`CALIBRATE`) points, reads back where it actually landed, and
   fits a linear correction model (`actual = scale * commanded + offset`)
   per axis using least squares. Cross-checks the fitted model's residual
   error against the reference points.
4. **Controller** (`controller.py`) — Applies the calibration model to
   pre-correct every `MOVE`/`HOME` command so the real machine lands as
   close as possible to the intended target, then logs the resulting
   positional error for each move ("consistent, error-free output").
5. **Verification** (`run_tests.py`) — Runs 30 repeated test cycles, each
   with fresh (but reproducible) machine imperfections, comparing
   **with-calibration** vs **without-calibration** performance to confirm
   the system maintains accuracy and repeatability over time.

## Files

| File | Purpose |
|---|---|
| `instructions.py` | Parses structured MOVE/HOME/CALIBRATE/WAIT instructions |
| `machine.py` | Simulated machine with realistic offset/scale/noise error |
| `calibration.py` | Least-squares calibration model + residual cross-check |
| `controller.py` | Executes a program: calibrate, then move with correction |
| `run_tests.py` | Repeated verification cycles, with vs. without calibration |
| `results.png` | Output chart: positional error across 30 verification runs |

## Running it

```bash
pip install matplotlib
python3 run_tests.py
```

## Sample Results (30 verification cycles)

| Metric | With Calibration | Without Calibration |
|---|---|---|
| Avg mean positional error | 0.231 | 2.180 |
| Avg max positional error | 0.418 | 2.601 |
| Std dev of mean error (repeatability) | 0.048 | 0.068 |
| Runs within 0.5 tolerance | 23/30 | 0/30 |

Calibration reduces average positional error by roughly **10x** and brings
the vast majority of runs within tolerance, while also tightening
run-to-run variance (better repeatability) — demonstrating why calibration
and cross-checking are essential for consistent machine accuracy.

## Extending this

- Add a 3rd axis (Z) for full 3D positioning.
- Use a higher-order (quadratic) calibration fit for non-linear mechanical
  error instead of a straight-line model.
- Replace `machine.py` with a real serial/USB interface to actual hardware
  (e.g. a CNC controller or robotic arm).
