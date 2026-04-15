from __future__ import annotations

import argparse
from pathlib import Path

from src.cpu import CPUSimulator


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run a small MIPS-like CPU simulator over binary instruction files."
    )
    parser.add_argument(
        "--program",
        type=Path,
        default=DATA_DIR / "test1.bin",
        help="Path to the .bin instruction file.",
    )
    parser.add_argument(
        "--memory",
        type=Path,
        default=DATA_DIR / "memory.txt",
        help="Path to the memory initialization file.",
    )
    parser.add_argument(
        "--out-control",
        type=Path,
        default=OUTPUTS_DIR / "out_control.txt",
        help="Path to the control-signal output file.",
    )
    parser.add_argument(
        "--out-registers",
        type=Path,
        default=OUTPUTS_DIR / "out_registers.txt",
        help="Path to the register-trace output file.",
    )
    parser.add_argument(
        "--out-memory",
        type=Path,
        default=OUTPUTS_DIR / "out_memory.txt",
        help="Path to the final memory dump output file.",
    )
    parser.add_argument(
        "--out-cycles",
        type=Path,
        default=OUTPUTS_DIR / "cycle_trace.txt",
        help="Path to the human-readable cycle-by-cycle execution log.",
    )
    return parser


def write_lines(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_memory(path: Path, memory_dump: list[int]) -> None:
    write_lines(path, [str(value) for value in memory_dump])


def write_cycle_trace(path: Path, cycle_results) -> None:
    lines: list[str] = []
    for result in cycle_results:
        lines.extend(
            [
                f"Cycle {result.cycle}",
                f"  PC: {result.pc}",
                f"  Instruction: {result.instruction}",
                f"  Decoded as: {result.mnemonic}",
                f"  Control: {result.control_signals}",
                f"  Registers before: {result.registers_before}",
                f"  Registers after: {result.registers_after}",
                f"  Memory: {result.memory_change}",
                f"  Note: {result.note}",
                "",
            ]
        )
    write_lines(path, lines[:-1] if lines else lines)


def main() -> None:
    args = build_parser().parse_args()

    simulator = CPUSimulator()
    simulator.load_program(args.program)
    simulator.load_memory(args.memory if args.memory.exists() else None)

    cycle_results, control_lines, register_lines, memory_dump = simulator.run()
    write_lines(args.out_control, control_lines)
    write_lines(args.out_registers, register_lines)
    write_memory(args.out_memory, memory_dump)
    write_cycle_trace(args.out_cycles, cycle_results)

    print("Simulation complete.")
    print(f"Cycles executed: {len(cycle_results)}")
    print(f"Control output: {args.out_control.resolve()}")
    print(f"Register output: {args.out_registers.resolve()}")
    print(f"Memory output: {args.out_memory.resolve()}")
    print(f"Cycle trace: {args.out_cycles.resolve()}")


if __name__ == "__main__":
    main()
