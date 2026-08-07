"""
Calibrates the machine's positional accuracy using known reference points.

Approach:
  1. Command the machine to visit known reference (target) coordinates.
  2. Read back the machine's actual reported position at each point.
  3. Fit a simple linear correction model per axis:
         actual = scale * commanded + offset
     Solve for `scale` and `offset` via least squares using the
     reference points, then invert the model so future commands can be
     pre-corrected to land on the intended target.
  4. Cross-check the fitted model against the same reference points to
     report residual (post-calibration) error.
"""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class AxisCalibration:
    scale: float
    offset: float

    def correct_command(self, target: float) -> float:
        """
        Given a desired TRUE target position, compute the commanded value
        to send to the machine so that, after its real-world scale/offset
        distortion, it actually lands on `target`.
        """
        if self.scale == 0:
            return target
        return (target - self.offset) / self.scale


def _least_squares_fit(commanded: List[float], actual: List[float]) -> Tuple[float, float]:
    """Fit actual = scale * commanded + offset using least squares."""
    n = len(commanded)
    mean_c = sum(commanded) / n
    mean_a = sum(actual) / n

    num = sum((c - mean_c) * (a - mean_a) for c, a in zip(commanded, actual))
    den = sum((c - mean_c) ** 2 for c in commanded)

    scale = num / den if den != 0 else 1.0
    offset = mean_a - scale * mean_c
    return scale, offset


class Calibrator:
    def __init__(self):
        self.commanded_x, self.actual_x = [], []
        self.commanded_y, self.actual_y = [], []
        self.x_cal: AxisCalibration = None
        self.y_cal: AxisCalibration = None

    def add_reference_point(self, commanded_x, commanded_y, actual_x, actual_y):
        self.commanded_x.append(commanded_x)
        self.actual_x.append(actual_x)
        self.commanded_y.append(commanded_y)
        self.actual_y.append(actual_y)

    def fit(self):
        """Cross-check requires >= 2 distinct reference points per axis."""
        if len(self.commanded_x) < 2:
            raise ValueError("Need at least 2 calibration reference points to fit a model")

        sx, ox = _least_squares_fit(self.commanded_x, self.actual_x)
        sy, oy = _least_squares_fit(self.commanded_y, self.actual_y)

        self.x_cal = AxisCalibration(scale=sx, offset=ox)
        self.y_cal = AxisCalibration(scale=sy, offset=oy)
        return self.x_cal, self.y_cal

    def residual_error(self):
        """
        Cross-check: apply the fitted model's forward prediction against
        the reference points used to build it, and report residual error
        (should be small if the linear model fits well).
        """
        errors = []
        for cx, ax in zip(self.commanded_x, self.actual_x):
            predicted = self.x_cal.scale * cx + self.x_cal.offset
            errors.append(abs(predicted - ax))
        for cy, ay in zip(self.commanded_y, self.actual_y):
            predicted = self.y_cal.scale * cy + self.y_cal.offset
            errors.append(abs(predicted - ay))
        return sum(errors) / len(errors) if errors else 0.0