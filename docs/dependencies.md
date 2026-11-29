# Dependencies

Toolchain and environment requirements for building and testing
GarageWorks projects. See [architecture.md](architecture.md) for how these
tools fit into the stage pipeline.

## Linux distro

Tested with Ubuntu 24.04.4 LTS and Fedora 41 and 42. Any newer major Linux
distro is expected to work.

## SBT

This project pins sbt 1.11.7 (see `project/build.properties`). sbt 2.x is
not used yet because the Maven Central publishing plugins (`sbt-sonatype`,
`sbt-pgp`) do not have a stable sbt 2.x build. The installed `sbt` launcher
automatically fetches and uses the pinned version.

## Verilator

Verilator 5.044 has been tested. `sh misc/build_verilator.sh INSTDIR` builds
and installs it locally; add `INSTDIR/bin` to `PATH`.

## FPGA environment (Vivado/Vitis, AMD Alveo V80 + AVED)

`fpgatiming`/`aved`/`buildhw`/`programhw` need Vivado/Vitis 2025.1 and the
AVED Arm cross compiler on `PATH`, e.g.:

```
export XILINXD_LICENSE_FILE=...
source $INSTDIR/2025.1/Vitis/settings64.sh
export PATH="$INSTDIR/2025.1/gnu/armr5/lin/gcc-arm-none-eabi/bin:$PATH"
```

`programhw` also needs passwordless sudo for the PCIe rescan and `ami_tool`
(`gwscript --sudoers` prints the line to add). See `python/garageworks/gwscript/config.py`'s
module docstring for the full per-stage tool list.
