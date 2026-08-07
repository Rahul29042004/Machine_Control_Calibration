"""
Performs repeated verification cycles to check the machine control
system's accuracy AND repeatability across multiple test runs, with
and without calibration enabled -- matching:

  "Performed repeated verification cycles to maintain accuracy and
   repeatability across multiple test runs."
"""

import statistics
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from machine import Machine
from controller import run_program

TEST_PROGRAM = """
# Reference points for calibration
CALIBRATE X0 Y0
CALIBRATE X100 Y0
CALIBRATE X0 Y100
CALIBRATE X100 Y100

# Actual work moves to verify
HOME
MOVE X25 Y25
MOVE X50 Y50
MOVE X75 Y10
MOVE X10 Y90
MOVE X60 Y40
"""

TOLERANCE = 0.5     # acceptable positional error (units)
NUM_RUNS = 30        # repeated verification cycles


def run_cycle(seed, use_calibration=True):
    machine = Machine(seed=seed)
    program = TEST_PROGRAM if use_calibration else strip_calibration(TEST_PROGRAM)
    report = run_program(program, machine, tolerance=TOLERANCE)
    return report


def strip_calibration(program_text):
    return "\n".join(
        line for line in program_text.splitlines()
        if not line.strip().upper().startswith("CALIBRATE")
    )


def run():
    print(f"Running {NUM_RUNS} verification cycles (with vs. without calibration)\n")

    with_cal_means, without_cal_means = [], []
    with_cal_max, without_cal_max = [], []
    pass_count_with, pass_count_without = 0, 0

    for run_id in range(NUM_RUNS):
        seed = run_id  # different machine noise each cycle, but reproducible

        report_cal = run_cycle(seed, use_calibration=True)
        report_nocal = run_cycle(seed, use_calibration=False)

        with_cal_means.append(report_cal.mean_error())
        without_cal_means.append(report_nocal.mean_error())
        with_cal_max.append(report_cal.max_error())
        without_cal_max.append(report_nocal.max_error())

        if report_cal.max_error() <= TOLERANCE:
            pass_count_with += 1
        if report_nocal.max_error() <= TOLERANCE:
            pass_count_without += 1

    print(f"{'Metric':<35}{'With Calibration':>18}{'Without Calibration':>22}")
    print("-" * 75)
    print(f"{'Avg mean positional error':<35}{statistics.mean(with_cal_means):>18.3f}{statistics.mean(without_cal_means):>22.3f}")
    print(f"{'Avg max positional error':<35}{statistics.mean(with_cal_max):>18.3f}{statistics.mean(without_cal_max):>22.3f}")
    print(f"{'Std dev of mean error (repeatability)':<35}{statistics.stdev(with_cal_means):>18.3f}{statistics.stdev(without_cal_means):>22.3f}")
    print(f"{'Runs within tolerance (' + str(TOLERANCE) + ')':<35}{f'{pass_count_with}/{NUM_RUNS}':>18}{f'{pass_count_without}/{NUM_RUNS}':>22}")

    plot_results(with_cal_means, without_cal_means)


def plot_results(with_cal, without_cal):
    fig, ax = plt.subplots(figsize=(8, 5))
    runs = list(range(1, len(with_cal) + 1))

    ax.plot(runs, with_cal, marker="o", label="With Calibration", color="tab:green")
    ax.plot(runs, without_cal, marker="x", label="Without Calibration", color="tab:red")
    ax.axhline(y=TOLERANCE, color="gray", linestyle="--", linewidth=1, label=f"Tolerance ({TOLERANCE})")

    ax.set_xlabel("Verification Cycle (Run #)")
    ax.set_ylabel("Mean Positional Error")
    ax.set_title("Positional Accuracy Across Repeated Verification Cycles")
    ax.legend()
    fig.tight_layout()

    plt.savefig("results.png", dpi=150)
    print("\nSaved chart to results.png")


if __name__ == "__main__":
    run()