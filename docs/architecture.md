# Architecture Notes

## Module Responsibilities

- `src/control_unit.py`
  Maps instruction opcodes to the control-signal pattern emitted in the assignment output files.

- `src/registers.py`
  Stores and exposes the simulated register file.

- `src/memory.py`
  Handles word-addressable memory loading, reads, writes, and dumping.

- `src/cpu.py`
  Coordinates fetch, decode, execute, branch handling, and per-cycle result generation.

- `src/main.py`
  Provides the command-line interface and writes output artifacts.

## Supported Instructions

- R-type: `add`, `sub`
- I-type arithmetic: `addi`
- Memory: `lw`, `sw`
- Branching: `beq`, `bne`

## Output Artifacts

- `out_control.txt`: encoded control signals per cycle
- `out_registers.txt`: PC and register snapshot before each instruction executes
- `out_memory.txt`: full memory state after execution
- `cycle_trace.txt`: readable per-cycle explanation for debugging and demos
