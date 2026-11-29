def test_setup_scaffolds_expected_files(run_gws, project_dir):
    result = run_gws(["--setup", "mypkg.MyTop"])
    assert result.returncode == 0, result.stderr

    gwconfig = (project_dir / ".gwconfig").read_text()
    assert "chiseltop=mypkg.MyTop" in gwconfig
    assert "testdir=gwtests" in gwconfig
    # Regression test: setup_wizard._scaffold() must both *write* tests=base
    # to .gwconfig and *return* it in its in-memory dict (config.load_config()
    # uses the return value as CONFIG for the current process) -- a past bug
    # had these two out of sync, see setup_wizard.py's module docstring.
    assert "tests=base" in gwconfig

    testdir = project_dir / "gwtests"
    assert (testdir / "Makefile.gw").exists()
    assert (testdir / "mypkg.mk").exists()
    assert (testdir / "mypkg_bridge.py").exists()
    assert "MypkgBridge" in (testdir / "mypkg_bridge.py").read_text()
    assert (testdir / "tb_base.py").exists()


def test_setup_requires_dotted_chiseltop(run_gws):
    result = run_gws(["--setup", "notdotted"])
    assert result.returncode == 1
    assert "chiseltop must be" in result.stderr


def test_setup_refuses_when_gwconfig_already_exists(run_gws, project_dir):
    first = run_gws(["--setup", "mypkg.MyTop"])
    assert first.returncode == 0, first.stderr

    second = run_gws(["--setup", "other.Other"])
    assert second.returncode == 1
    assert "already exists" in second.stderr

    assert "chiseltop=mypkg.MyTop" in (project_dir / ".gwconfig").read_text()
