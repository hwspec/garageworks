# AXI utilities for Chisel

Reference for the Chisel-side AXI bundles and bus functional models (BFMs)
that GarageWorks provides. See [architecture.md](architecture.md) for how
these fit into the bridge/dispatcher design.

Tested on Chisel 7.9.0 and Verilator 5.044.

The AXI utilities are not a full-featured AXI reference implementation.
They provide minimal and clean interfaces, practical subsets of the
protocol, and helpers that simplify testbench development.

## AXI port bundles

Predefined AXI bundles that can be directly instantiated in your Chisel
modules:

```scala
class MyModule(AxiAddrBW: Int = 24) extends Module {
  val io = IO(new Bundle {
    val axi = new AxiLite32IO(AxiAddrBW)
  })
}
```

## Simplified bus functional models (BFMs)

Example usage of the higher-level interface:

```scala
"test MyModule" should "pass" in {
  simulate(new MyModule) { dut =>
    val bfm = new Axi4Lite32BFM(dut)
    bfm.initMaster()
    val bresp = bfm.write(0x10, 0x123L)  // write 0x123 to the address 0x10
    val (rdata, rresp) = bfm.read(0x10)  // read the address 0x10
    ...
  }
}
```

Lower-level channel methods are also available when finer control is needed:
`sendAW(...)`, `sendW(...)`, `sendSimulAWW(...)`, `recvB(...)`,
`sendAR(...)`, `recvR(...)`.
