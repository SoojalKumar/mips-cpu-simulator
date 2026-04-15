# MIPS Instruction Set Simulator

`MIPS Instruction Set Simulator` is a Python-based CPU simulation tool for a simplified MIPS-like architecture. It models the full instruction lifecycle across fetch, decode, execute, register updates, memory access, branching, and control-signal generation, while exporting multiple execution artifacts for debugging and analysis.

## What Problem It Solves

CPU behavior can feel abstract when it is only described in lecture slides or datapath diagrams. This project makes that process concrete by simulating how instructions move through a simple processor model. It helps users inspect:

- how control signals change by instruction type
- how registers evolve over time
- how load/store operations affect memory
- how branches alter program flow

## CPU Simulation Flow

Each instruction goes through the core processor stages:

1. `Fetch`: read the next 32-bit instruction from the program using the current PC.
2. `Decode`: extract opcode, register fields, immediate, and function code.
3. `Execute`: run ALU arithmetic, immediate arithmetic, memory access, or branch logic.
4. `Write Back`: update registers or memory and advance the PC.

## Features

- Modular architecture with dedicated CPU, control unit, memory, and register modules
- Support for MIPS-like `add`, `sub`, `addi`, `lw`, `sw`, `beq`, and `bne`
- Control-signal export to `out_control.txt`
- Register-state export to `out_registers.txt`
- Final memory dump export to `out_memory.txt`
- Cycle-by-cycle human-readable execution trace
- CLI-based execution with configurable input and output paths
- Better error handling for unsupported instructions and invalid memory access

## Tech Stack

- Python 3.10+
- Standard library only

## Project Structure

```text
.
├── data/
│   ├── alpha.bin
│   ├── memory.txt
│   ├── test0.bin
│   ├── test1.bin
│   └── test2.bin
├── docs/
│   └── architecture.md
├── outputs/
│   ├── cycle_trace.txt
│   ├── out_control.txt
│   ├── out_memory.txt
│   └── out_registers.txt
├── src/
│   ├── control_unit.py
│   ├── cpu.py
│   ├── main.py
│   ├── memory.py
│   └── registers.py
├── .gitignore
├── README.md
├── pyproject.toml
└── requirements.txt
```

## How To Run

Run the default sample program:

```bash
python -m src.main
```

Run a specific binary with a memory file:

```bash
python -m src.main --program data/test2.bin --memory data/memory.txt
```

Run the arithmetic-only sample:

```bash
python -m src.main --program data/alpha.bin --memory data/memory.txt
```

## Example Input / Output

Example program input:

```text
00100000000000010000000000000000
00100000000000100000000000000101
00010000001000100000000000000010
```

Example cycle trace output:

```text
Cycle 1
  PC: 65536
  Instruction: 00100000000000010000000000000000
  Decoded as: addi
  Control: 0101000000
```

## Why This Project Is Important

This project is important because it demonstrates systems thinking, low-level execution modeling, and software design in the same codebase. It goes beyond a one-file assignment and becomes a reusable CPU-simulation tool that is easier to understand, test, and extend. For recruiters, it shows comfort with computer architecture concepts, CLI tooling, refactoring, and clean module design.
