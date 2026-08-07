"""
Simulates a low-cost machine (e.g. a gantry/positioning stage) that does
NOT move perfectly. Real machines have:
  - a fixed mechanical offset (misaligned origin)
  - a slight scale error (belt/lead-screw imprecision)
  - random noise (vibration, backlash)

This is what makes calibration necessary.
"""

import random


class Machine:
    def __init__(self, offset_x=1.2, offset_y=-0.8, scale_x=1.015,
                 scale_y=0.988, noise_std=0.15, seed=None):
        # "Hidden" real-world imperfections the controller doesn't know about
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.scale_x = scale_x
        self.scale_y = scale_y
        self.noise_std = noise_std
        self._rng = random.Random(seed)

        # true physical position (unknown to the controller directly)
        self.true_x = 0.0
        self.true_y = 0.0

    def move_to(self, target_x, target_y):
        """
        Command the machine to move to a commanded (target_x, target_y).
        The ACTUAL resulting position is distorted by offset/scale/noise,
        simulating real mechanical imprecision.
        """
        actual_x = target_x * self.scale_x + self.offset_x + self._rng.gauss(0, self.noise_std)
        actual_y = target_y * self.scale_y + self.offset_y + self._rng.gauss(0, self.noise_std)
        self.true_x, self.true_y = actual_x, actual_y
        return self.true_x, self.true_y

    def read_position(self):
        """Simulate a sensor/encoder reading of the current true position."""
        return self.true_x, self.true_y