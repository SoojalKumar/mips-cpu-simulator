from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.control_unit import ControlUnit
from src.memory import Memory
from src.registers import RegisterFile


PC_START = 65536
INSTRUCTION_SIZE = 32
MAX_INSTRUCTIONS = 100


@dataclass(frozen=True)
class Instruction:
    raw: str
    opcode: str
    rs: int
    rt: int
    rd: int
    immediate: int
    funct: str

    @property
    def mnemonic(self) -> str:
        if self.opcode == "000000":
            if self.funct == "100000":
                return "add"
            if self.funct == "100010":
                return "sub"
        elif self.opcode == "001000":
            return "addi"
        elif self.opcode == "100011":
            return "lw"
        elif self.opcode == "101011":
            return "sw"
        elif self.opcode == "000100":
            return "beq"
        elif self.opcode == "000101":
            return "bne"
        return "unknown"


@dataclass(frozen=True)
class CycleResult:
    cycle: int
    pc: int
    instruction: str
    mnemonic: str
    control_signals: str
    registers_before: list[int]
    registers_after: list[int]
    memory_change: str
    note: str


class CPUSimulator:
    """Runs a small MIPS-like CPU model over binary instruction files."""

    def __init__(self, memory_size_words: int = 1024):
        self.registers = RegisterFile()
        self.memory = Memory(size_words=memory_size_words)
        self.pc = PC_START
        self.zero_flag = False
        self._instructions: list[Instruction] = []

    def load_program(self, program_path: Path) -> None:
        raw_instructions: list[Instruction] = []
        for line_number, line in enumerate(
            program_path.read_text(encoding="utf-8").splitlines()
        ):
            if line_number >= MAX_INSTRUCTIONS:
                break
            binary = line.strip()
            if len(binary) != INSTRUCTION_SIZE:
                continue
            raw_instructions.append(self._decode_instruction(binary))
        self._instructions = raw_instructions

    def load_memory(self, memory_path: Path | None) -> None:
        if memory_path is not None:
            self.memory.load_from_file(memory_path)

    def run(self) -> tuple[list[CycleResult], list[str], list[str], list[int]]:
        cycle_results: list[CycleResult] = []
        control_lines: list[str] = []
        register_lines: list[str] = []

        cycle = 0
        while self._pc_in_range():
            instruction_index = (self.pc - PC_START) // 4
            instruction = self._instructions[instruction_index]
            registers_before = self.registers.snapshot()
            control_signal = ControlUnit.decode(instruction.opcode).encode(self.zero_flag)
            control_lines.append(control_signal)
            register_lines.append(self._format_register_snapshot(self.pc, registers_before))

            cycle += 1
            memory_change = "none"
            note = "sequential execution"
            next_pc = self.pc + 4

            if instruction.mnemonic == "add":
                result = self.registers.read(instruction.rs) + self.registers.read(instruction.rt)
                self.registers.write(instruction.rd, result)
                self.zero_flag = result == 0
            elif instruction.mnemonic == "sub":
                result = self.registers.read(instruction.rs) - self.registers.read(instruction.rt)
                self.registers.write(instruction.rd, result)
                self.zero_flag = result == 0
            elif instruction.mnemonic == "addi":
                result = self.registers.read(instruction.rs) + instruction.immediate
                self.registers.write(instruction.rt, result)
                self.zero_flag = result == 0
            elif instruction.mnemonic == "lw":
                byte_address = self.registers.read(instruction.rs) + instruction.immediate
                loaded_value = self.memory.read_word(byte_address)
                self.registers.write(instruction.rt, loaded_value)
                self.zero_flag = loaded_value == 0
                memory_change = f"read mem[{byte_address}] -> r{instruction.rt}={loaded_value}"
            elif instruction.mnemonic == "sw":
                byte_address = self.registers.read(instruction.rs) + instruction.immediate
                stored_value = self.registers.read(instruction.rt)
                self.memory.write_word(byte_address, stored_value)
                self.zero_flag = stored_value == 0
                memory_change = f"write r{instruction.rt}={stored_value} -> mem[{byte_address}]"
            elif instruction.mnemonic == "beq":
                taken = self.registers.read(instruction.rs) == self.registers.read(instruction.rt)
                self.zero_flag = taken
                if taken:
                    next_pc = self.pc + 4 + (instruction.immediate << 2)
                    note = f"branch taken to {next_pc}"
                else:
                    note = "branch not taken"
            elif instruction.mnemonic == "bne":
                taken = self.registers.read(instruction.rs) != self.registers.read(instruction.rt)
                self.zero_flag = taken
                if taken:
                    next_pc = self.pc + 4 + (instruction.immediate << 2)
                    note = f"branch taken to {next_pc}"
                else:
                    note = "branch not taken"
            else:
                raise ValueError(f"Unsupported instruction encountered: {instruction.raw}")

            registers_after = self.registers.snapshot()
            cycle_results.append(
                CycleResult(
                    cycle=cycle,
                    pc=self.pc,
                    instruction=instruction.raw,
                    mnemonic=instruction.mnemonic,
                    control_signals=control_signal,
                    registers_before=registers_before,
                    registers_after=registers_after,
                    memory_change=memory_change,
                    note=note,
                )
            )

            self.pc = next_pc
            if self.pc != PC_START + len(self._instructions) * 4 and not self._pc_in_range():
                raise RuntimeError(
                    f"Program counter moved out of range after cycle {cycle}: {self.pc}"
                )

        return cycle_results, control_lines, register_lines, self.memory.dump()

    def _pc_in_range(self) -> bool:
        return PC_START <= self.pc < PC_START + (len(self._instructions) * 4)

    @staticmethod
    def _format_register_snapshot(pc: int, registers: list[int]) -> str:
        return "|".join(str(value) for value in [pc] + registers)

    @staticmethod
    def _decode_instruction(binary: str) -> Instruction:
        return Instruction(
            raw=binary,
            opcode=binary[:6],
            rs=int(binary[6:11], 2),
            rt=int(binary[11:16], 2),
            rd=int(binary[16:21], 2),
            immediate=CPUSimulator._sign_extend(int(binary[16:32], 2)),
            funct=binary[26:32],
        )

    @staticmethod
    def _sign_extend(value: int) -> int:
        return value - 0x10000 if value & 0x8000 else value
