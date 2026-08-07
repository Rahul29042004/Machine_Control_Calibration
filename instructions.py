"""
Parses structured input instructions for the machine control system.

Supported instruction format (one per line), similar to simplified G-code:
    MOVE X<val> Y<val>       -> move to absolute X,Y position
    HOME                     -> return to origin (0,0)
    CALIBRATE X<val> Y<val>  -> visit a known reference point for calibration
    WAIT <seconds>           -> pause (simulated, no-op in this sim)

Example:
    HOME
    CALIBRATE X0 Y0
    CALIBRATE X100 Y0
    CALIBRATE X100 Y100
    MOVE X50 Y50
    MOVE X10 Y90
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Instruction:
    command: str
    x: Optional[float] = None
    y: Optional[float] = None
    seconds: Optional[float] = None
    raw: str = ""


def parse_line(line: str) -> Optional[Instruction]:
    line = line.strip()
    if not line or line.startswith("#"):
        return None

    parts = line.split()
    cmd = parts[0].upper()

    if cmd == "HOME":
        return Instruction(command="HOME", x=0.0, y=0.0, raw=line)

    if cmd in ("MOVE", "CALIBRATE"):
        x = y = None
        for token in parts[1:]:
            if token.upper().startswith("X"):
                x = float(token[1:])
            elif token.upper().startswith("Y"):
                y = float(token[1:])
        if x is None or y is None:
            raise ValueError(f"Malformed instruction, missing X/Y: '{line}'")
        return Instruction(command=cmd, x=x, y=y, raw=line)

    if cmd == "WAIT":
        seconds = float(parts[1]) if len(parts) > 1 else 0.0
        return Instruction(command="WAIT", seconds=seconds, raw=line)

    raise ValueError(f"Unknown instruction: '{line}'")


def parse_program(text: str):
    """Parse a multi-line instruction program into a list of Instructions."""
    instructions = []
    for line in text.splitlines():
        instr = parse_line(line)
        if instr is not None:
            instructions.append(instr)
    return instructions