"""Skill commands: ship dotman's agent skill (SKILL.md) to LLM tools."""

from importlib.resources import files
from pathlib import Path
from typing import Annotated

import typer

from dotman.cli_utils import app, console

skill_app = typer.Typer(
    name="skill",
    help="Install the dotman skill for AI agents (Claude Code, Codex, ...).",
    no_args_is_help=True,
)
app.add_typer(skill_app)


def _skill_text() -> str:
    return files("dotman").joinpath("skill/SKILL.md").read_text()


@skill_app.command(name="show")
def show_skill() -> None:
    """Print the skill, e.g. to paste into an agent that has no skills dir."""
    print(_skill_text(), end="")


@skill_app.command(name="install")
def install_skill(
    skills_dir: Annotated[
        Path,
        typer.Option(
            "--dir",
            "-d",
            help="Skills directory (e.g. ~/.agents/skills, ./.claude/skills)",
        ),
    ] = Path("~/.claude/skills"),
    force: Annotated[
        bool, typer.Option("--force", "-f", help="Overwrite an existing skill")
    ] = False,
) -> None:
    """Install the skill as <dir>/dotman/SKILL.md."""
    dest = skills_dir.expanduser() / "dotman" / "SKILL.md"
    text = _skill_text()
    if dest.exists() and dest.read_text() != text and not force:
        console.print(f"[yellow]{dest} exists and differs. Use --force.[/yellow]")
        raise typer.Exit(1)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text)
    console.print(f"[green]Installed:[/green] {dest}")
