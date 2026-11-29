def test_help_exits_zero(run_gws):
    result = run_gws(["--help"])
    assert result.returncode == 0
    assert "usage" in result.stdout.lower()


def test_version_exits_zero(run_gws):
    result = run_gws(["--version"])
    assert result.returncode == 0
    assert "gwscript" in result.stdout.lower()


def test_missing_config_fails_with_actionable_message(run_gws):
    result = run_gws([])
    assert result.returncode == 1
    assert "Missing config file" in result.stderr
    assert "--setup" in result.stderr
