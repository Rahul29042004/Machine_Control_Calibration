"""
Automated Machine Control with Data Calibration

Pipeline:
  1. Parse a structured instruction program (instructions.py).
  2. Run any CALIBRATE steps first: send the machine to known reference
     points, read back actual positions, and fit a correction model
     (calibration.py).
  3. Execute MOVE / HOME instructions, pre-correcting each commanded
     position using the fitted calibration model so the machine's real
     (noisy/offset) output lands as close as possible to the intended
     target ("accurately follow structured input instructions").
  4. After each move, cross-check the resulting actual position against
     the intended target and record the positional error
     ("consistent, error-free output").
"""

from dataclasses import dataclass, field
from typing import List

from instructions import parse_program, Instruction
from machine import Machine
from calibration import Calibrator


@dataclass
class MoveLog:
    instruction: str
    target_x: float
    target_y: float
    actual_x: float
    actual_y: float
    error: float


@dataclass
class RunReport:
    calibrated: bool = False
    calibration_residual: float = 0.0
    logs: List[MoveLog] = field(default_factory=list)

    def move_errors(self):
        return [log.error for log in self.logs]

    def mean_error(self):
        errs = self.move_errors()
        return sum(errs) / len(errs) if errs else 0.0

    def max_error(self):
        errs = self.move_errors()
        return max(errs) if errs else 0.0


def run_program(program_text: str, machine: Machine, tolerance: float = 0.5) -> RunReport:
    instructions = parse_program(program_text)
    report = RunReport()
    calibrator = Calibrator()

    # --- Pass 1: run CALIBRATE steps to build the correction model ---
    calibrate_instrs = [i for i in instructions if i.command == "CALIBRATE"]
    for instr in calibrate_instrs:
        actual_x, actual_y = machine.move_to(instr.x, instr.y)
        calibrator.add_reference_point(instr.x, instr.y, actual_x, actual_y)

    if len(calibrate_instrs) >= 2:
        calibrator.fit()
        report.calibrated = True
        report.calibration_residual = calibrator.residual_error()

    # --- Pass 2: execute MOVE / HOME instructions using calibrated commands ---
    for instr in instructions:
        if instr.command not in ("MOVE", "HOME"):
            continue

        target_x, target_y = instr.x, instr.y

        if report.calibrated:
            # Pre-correct the commanded position so the machine's real
            # (distorted) output lands on the intended target.
            cmd_x = calibrator.x_cal.correct_command(target_x)
            cmd_y = calibrator.y_cal.correct_command(target_y)
        else:
            cmd_x, cmd_y = target_x, target_y

        actual_x, actual_y = machine.move_to(cmd_x, cmd_y)
        error = ((actual_x - target_x) ** 2 + (actual_y - target_y) ** 2) ** 0.5

        report.logs.append(MoveLog(
            instruction=instr.raw,
            target_x=target_x, target_y=target_y,
            actual_x=actual_x, actual_y=actual_y,
            error=error,
        ))

    return report