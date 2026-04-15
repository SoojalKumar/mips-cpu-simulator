from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ControlSignals:
    reg_dst: str
    alu_src: str
    mem_to_reg: str
    reg_write: str
    mem_read: str
    mem_write: str
    branch: str
    alu_op: str

    def encode(self, zero_flag: bool) -> str:
        zero_bit = "1" if zero_flag else "0"
        return (
            f"{self.reg_dst}{self.alu_src}{self.mem_to_reg}{self.reg_write}"
            f"{self.mem_read}{self.mem_write}{self.branch}{self.alu_op}{zero_bit}"
        )


class ControlUnit:
    """Maps opcodes to the control pattern used by the simulator outputs."""

    _CONTROL_MAP = {
        "000000": ControlSignals("1", "X", "X", "1", "0", "0", "0", "10"),  # R-type
        "001000": ControlSignals("0", "1", "0", "1", "0", "0", "0", "00"),  # addi
        "100011": ControlSignals("0", "1", "1", "1", "1", "0", "0", "00"),  # lw
        "101011": ControlSignals("X", "1", "X", "0", "0", "1", "0", "00"),  # sw
        "000100": ControlSignals("X", "0", "X", "0", "0", "0", "1", "01"),  # beq
        "000101": ControlSignals("X", "0", "X", "0", "0", "0", "1", "11"),  # bne
    }

    @classmethod
    def decode(cls, opcode: str) -> ControlSignals:
        try:
            return cls._CONTROL_MAP[opcode]
        except KeyError as error:
            raise ValueError(f"Unsupported opcode: {opcode}") from error
