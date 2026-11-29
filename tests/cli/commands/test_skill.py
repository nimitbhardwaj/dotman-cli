"""Tests for the skill install/show commands."""

from dotman.cli import app


def test_install_writes_skill_and_refuses_overwrite(runner, tmp_path):
    result = runner.invoke(app, ["skill", "install", "--dir", str(tmp_path)])
    assert result.exit_code == 0, result.output
    skill = tmp_path / "dotman" / "SKILL.md"
    assert skill.read_text().startswith("---\nname: dotman\n")

    # Reinstalling identical content is a no-op success
    assert runner.invoke(app, ["skill", "install", "-d", str(tmp_path)]).exit_code == 0

    skill.write_text("edited")
    assert runner.invoke(app, ["skill", "install", "-d", str(tmp_path)]).exit_code == 1
    assert skill.read_text() == "edited"
    args = ["skill", "install", "-d", str(tmp_path), "-f"]
    assert runner.invoke(app, args).exit_code == 0
    assert skill.read_text().startswith("---\nname: dotman\n")


def test_show_prints_skill(runner):
    result = runner.invoke(app, ["skill", "show"])
    assert result.exit_code == 0
    assert "name: dotman" in result.output
