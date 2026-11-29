# Architecture

Internals and background for anyone working on GarageWorks itself (as
opposed to using it to test a design). See
[tutorial-chisel-dut.md](tutorial-chisel-dut.md) for the user-facing side.

## Internal structure

### Bridges

A cocotb testbench never pokes DUT signals directly; it only talks to a
bridge, which exposes common primitives (soft reset, AXI read/write,
expected-value checks) over whatever is actually under it:

- `garageworks.bridge.cocotb_bridge`: drives the DUT in a Verilator/cocotb
  simulation, through `cocotbext-axi`. Keeps cocotbext-axi's per-transaction
  AXI logging quiet by default; set `GW_AXI_LOG=1` to see it.
- `garageworks.bridge.aved_bridge`: drives the same test over an AXI4-Lite
  endpoint on real FPGA hardware, through `pyaved`.
- `garageworks.bridge.conv_cocotb_to_fpga`: a source-to-source translator
  that rewrites a simulation testbench (`tb_*.py`) into its FPGA-targeted
  form (`fpga_tb_*.py`), so the same testbench source drives both the `make
  <test>` (simulation) and `make hw_<test>` (FPGA) targets without manual
  changes.

### gwtests/ scaffolding

`Makefile.gw`, `<pkg>.mk`, `<pkg>_bridge.py`, and `tb_base.py` are generated
by `gws` itself (`setup_wizard.py`, on first run or via `--setup`/`--gwcd`)
the first time a project has no `.gwconfig` — they aren't hand-written or
checked into this repo for a target project. `<pkg>.mk` derives
`HWMODULENAME`/`PKGNAME` from `.gwconfig`'s `chiseltop=` at make time, so
editing `chiseltop` by hand doesn't require regenerating the file.

Every cocotb test module under `testdir` (`gwtests/` by default) must be
named `tb_<name>.py`, matching an entry in `.gwconfig`'s `tests=` list and
`Makefile.gw`'s rule `$(TARGETS) : ... MODULE=tb_$@` — e.g. `tests=base`
requires `tb_base.py`. `conv_cocotb_to_fpga` relies on this prefix too, when
rewriting a `tb_*.py` into its FPGA-targeted `fpga_tb_*.py` form (see
Bridges above).

### gwscript stage pipeline

`gwscript` drives a fixed stage pipeline, each stage recorded with its
dependencies, inputs, and provenance (host, tool versions, git commit) so
`--status`/`--resume` can tell what's stale and only re-run what's needed:

```
prereq -> rtlgen -> cocotb -> fpgatiming -> aved -> buildhw -> programhw -> testhw
```

- `prereq`/`rtlgen`/`cocotb` are the simulation stages: generate RTL from
  Chisel, then run the cocotb testbench against it on Verilator.
- `fpgatiming`/`aved`/`buildhw`/`programhw`/`testhw` are the FPGA stages,
  off by default (`--fpga` to opt in for one run, `--enable-fpga` to persist
  it in `.gwconfig`). `aved`/`buildhw`/`programhw`/`testhw` are also tracked
  per-backend/platform.
- State lives in two project-local files: `.gwstatus` (per-stage
  pending/running/success/failed/interrupted; intentionally hand-editable)
  and `.gwstage-results.json` (provenance, input fingerprints).
- `cocotb` and `testhw` accept test target names as stage arguments
  (`gws cocotb base loop`, `gws testhw base`; `-l/--list` prints the
  `TARGETS` from `<pkg>.mk`). Other stages reject positional arguments.
  Everything after the stage name goes to the stage, so gwscript options
  must precede it.
- `.gwlock` serializes one `gwscript` per project; `programhw`/`testhw` also
  take a per-board lock under `/tmp`, shared across users/projects.

See `python/garageworks/gwscript/config.py`'s module docstring for the exact
tool versions and dependencies each stage needs.

### Backend abstraction

FPGA stages are implemented against `garageworks.gwscript.backends.Backend`
(`fetch`/`build`/`program`/`test`), selected via `.gwconfig`'s `platform=`
key or `--platform`. The built-in backend is `aved` (AMD Alveo V80 + AVED).
A project can add its own backend as `module:ClassName` in a project-local
`gwbackends/` directory, the same extension point `testdir` uses for
`<pkg>_bridge.py`/`tb_base.py`.

### AXI dispatchers and shared configuration

The synthesizable Chisel side provides reusable modules for DUT-specific
control/status registers, queues, memories, and test sequencing, built on
the AXI utilities described in [axi-utilities.md](axi-utilities.md). A JSON
file generated from the Chisel side keeps design parameters and the AXI
address map consistent across the DUT, dispatcher, and cocotb testbench.

See [garageworks.md](garageworks.md) for Maven/PyPI package info, and
[dependencies.md](dependencies.md) for toolchain/environment setup.
