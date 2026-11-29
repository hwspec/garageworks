import json

import pytest


@pytest.fixture
def gw_project(run_gws, project_dir):
    """A freshly-scaffolded project with no stages run yet."""
    setup = run_gws(["--setup", "mypkg.MyTop"])
    assert setup.returncode == 0, setup.stderr
    return project_dir


def test_status_json_lists_all_stages(run_gws, gw_project):
    result = run_gws(["--status", "--json"])
    assert result.returncode == 0, result.stderr

    data = json.loads(result.stdout)
    stage_names = [s["stage"] for s in data["stages"]]
    assert stage_names == [
        "prereq", "rtlgen", "cocotb", "fpgatiming",
        "aved", "buildhw", "programhw", "testhw",
    ]


def test_next_json_reports_first_stage(run_gws, gw_project):
    result = run_gws(["--next", "--json"])
    assert result.returncode == 0, result.stderr

    data = json.loads(result.stdout)
    assert data["next"] == "prereq"


def test_dry_run_json_plans_from_the_top(run_gws, gw_project):
    result = run_gws(["--dry-run", "--json"])
    assert result.returncode == 0, result.stderr

    data = json.loads(result.stdout)
    assert data["plan"][0]["stage"] == "prereq"
    assert data["plan"][0]["action"] == "run"


def test_sudoers_prints_a_line(run_gws, gw_project):
    result = run_gws(["--sudoers"])
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip()


def test_clean_removes_state_files_without_fpga_or_sbt(run_gws, gw_project, project_dir):
    (project_dir / ".gwstatus").write_text("{}")
    result = run_gws(["--clean"])
    assert result.returncode == 0, result.stderr
    assert not (project_dir / ".gwstatus").exists()
    # --clean must not touch .gwconfig (only --clean-all does)
    assert (project_dir / ".gwconfig").exists()
