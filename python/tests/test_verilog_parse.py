"""verilog_parse.py is pure logic (no filesystem/subprocess side effects),
but it still lives under garageworks.gwscript, so importing it triggers the
same config.py argv/cwd side effect documented in conftest.py. Exercise it
through a subprocess with a throwaway valid .gwconfig in place, same as the
CLI tests, rather than importing it directly in the pytest process.
"""

import json
import sys

SCRIPT = """
import json
from garageworks.gwscript.verilog_parse import parse_module

text = %(text)r
try:
    name, params, ports = parse_module(text, want_name=%(want_name)r)
    print(json.dumps({"ok": True, "name": name, "params": params, "ports": ports}))
except ValueError as e:
    print(json.dumps({"ok": False, "error": str(e)}))
"""

SIMPLE_MODULE = """
module Dut #(
    parameter DW = 32
) (
    input  wire             clk,
    input  wire             rst_n,
    input  wire [DW-1:0]    din,
    output wire [DW-1:0]    dout
);
endmodule
"""


def _parse(project_dir, text, want_name=None):
    # A dummy .gwconfig is enough for config.py's module-level load to
    # succeed (see conftest.py's docstring) so importing verilog_parse here
    # doesn't abort the subprocess.
    (project_dir / ".gwconfig").write_text("chiseltop=dummy.Dummy\n")
    script = SCRIPT % {"text": text, "want_name": want_name}

    import subprocess

    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(project_dir),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def test_parse_simple_module(project_dir):
    data = _parse(project_dir, SIMPLE_MODULE)
    assert data["ok"]
    assert data["name"] == "Dut"
    assert data["params"] == [{"type": "", "name": "DW", "default": "32"}]
    port_names = [p["name"] for p in data["ports"]]
    assert port_names == ["clk", "rst_n", "din", "dout"]
    din = next(p for p in data["ports"] if p["name"] == "din")
    assert din["direction"] == "input"
    assert din["width_expr"] == "DW-1-(0)+1"


def test_parse_rejects_multiple_modules_without_top_hint(project_dir):
    text = SIMPLE_MODULE + "\nmodule Other(input wire a); endmodule\n"
    data = _parse(project_dir, text)
    assert not data["ok"]
    assert "multiple modules found" in data["error"]


def test_parse_selects_named_module(project_dir):
    text = SIMPLE_MODULE + "\nmodule Other(input wire a); endmodule\n"
    data = _parse(project_dir, text, want_name="Other")
    assert data["ok"]
    assert data["name"] == "Other"
    assert [p["name"] for p in data["ports"]] == ["a"]
