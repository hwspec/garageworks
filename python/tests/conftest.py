"""Shared fixtures for gwscript CLI tests.

IMPORTANT: never `import garageworks.gwscript` (or any of its submodules)
at module scope in a test file, and never do it outside of a subprocess.
`garageworks/gwscript/config.py` reads `sys.argv`/the current directory and
may call `sys.exit(1)` as a side effect of being *imported* -- it is built
to be a CLI entry point, not a library. Importing it directly from the
pytest process (e.g. during collection, with pytest's own argv and cwd)
would abort the whole test run. Always go through `run_gws()` below, which
runs gwscript in a fresh subprocess with a controlled argv/cwd/env, exactly
like a real invocation.
"""

import os
import subprocess
import sys

import pytest

_ENTRY = "import sys; from garageworks.gwscript.cli import main; sys.exit(main())"


@pytest.fixture
def project_dir(tmp_path):
    return tmp_path


@pytest.fixture
def run_gws(project_dir):
    """Run gwscript as a subprocess: run_gws(["--status", "--json"])."""

    def _run(args, cwd=None, env=None, input_text=""):
        full_env = os.environ.copy()
        full_env.setdefault("GW_NONINTERACTIVE", "1")
        if env:
            full_env.update(env)
        return subprocess.run(
            [sys.executable, "-c", _ENTRY, *args],
            cwd=str(cwd or project_dir),
            env=full_env,
            capture_output=True,
            text=True,
            input=input_text,
            timeout=60,
        )

    return _run
