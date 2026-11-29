# Agent Guidelines for Dotman

This file provides guidelines for AI agents operating in the Dotman repository.

## Build, Lint, and Test Commands

### Installation

```bash
# Install the package and dependencies
uv sync

# Install with dev dependencies
uv sync --dev
```

### Linting and Formatting

```bash
# Run ruff linter (checks E, F, I, UP rules)
uv run ruff check .

# Fix auto-fixable issues
uv run ruff check --fix .

# Format code with ruff
uv run ruff format .

# Run mypy type checker
uv run mypy .
```

### Testing

```bash
# Run all tests
uv run pytest

# Run a single test file
uv run pytest tests/core/test_config.py

# Run a specific test class
uv run pytest tests/core/test_config.py::TestConfig

# Run a specific test method
uv run pytest tests/core/test_config.py::TestConfig::test_load_global_config

# Run tests in a directory
uv run pytest tests/core/

# Run tests with verbose output
uv run pytest -v

# Run tests with coverage
uv run pytest --cov=dotman
```

### Code Coverage

```bash
# Run tests with coverage tracking
uv run coverage run -m pytest tests/ -q

# View coverage report in terminal
uv run coverage report

# View detailed coverage report by module
uv run coverage report -m

# Generate HTML coverage report (opens in browser)
uv run coverage html
# Open htmlcov/index.html in browser

# Generate XML coverage report (for CI/CD)
uv run coverage xml

# Generate JSON coverage report (for tools)
uv run coverage json

# Check coverage meets minimum threshold (fails if below 80%)
uv run coverage report --fail-under=80

# Combine coverage from multiple runs
uv run coverage combine

# Erase coverage data
uv run coverage erase
```

**Coverage Configuration**:
- Configuration file: `.coveragerc`
- Reports generated:
  - Terminal: `coverage report`
  - HTML: `htmlcov/index.html`  
  - XML: `coverage.xml` (CI/CD compatible)
  - JSON: `coverage.json` (tool integration)

**Coverage Goals**:
- Core modules (config, link_manager, template_engine, exceptions): 95%+
- Overall project coverage: 80%+
- CLI integration tests: Improve from 0% to 70%

### Running the Application

```bash
# Run dotman CLI
dotman --help

# Initialize in a directory
dotman init

# Deploy dotfiles
dotman deploy

# Dry run deployment
dotman deploy --dry-run
```

## Code Style Guidelines

### Imports

- Use isort-style ordering: future → standard-library → third-party → first-party → local-folder
- Combine as-imports where appropriate
- Keep imports sorted alphabetically within sections
- Example:

  ```python
  from pathlib import Path
  from typing import Annotated

  import typer
  from rich.console import Console

  from dotman.config import Config
  from dotman.exceptions import DotmanError
  ```

### Formatting

- Use ruff formatter with default settings
- Double quotes for strings
- Space indentation (4 spaces)
- No trailing commas
- Keep line length reasonable (default ruff: 88 chars)

### Type Hints

- Use type hints for function signatures
- Prefer `pathlib.Path` over string paths
- Use `| None` syntax (Python 3.10+ union syntax)
- Annotated types for CLI arguments:
  ```python
  def deploy(
      packages: Annotated[
          list[str] | None,
          typer.Argument(help="Packages to deploy"),
      ] = None,
  ) -> None:
  ```

### Naming Conventions

- **Classes**: PascalCase (e.g., `LinkManager`, `Config`)
- **Functions/Variables**: snake_case (e.g., `get_link_status`, `backup_dir`)
- **Constants**: UPPER_SNAKE_CASE (e.g., `TEMPLATE_PATTERN`)
- **Private Methods**: leading underscore (e.g., `_create_symlink`)
- **Module Names**: snake_case

### Error Handling

- Use custom exception hierarchy extending `DotmanError`
- Catch specific exceptions, not bare `Exception`
- Provide meaningful error messages
- Example:

  ```python
  class DotmanError(Exception):
      """Base exception for all Dotman errors."""
      pass

  class LinkExistsError(LinkError):
      """Target already exists and is not a symlink."""
      pass
  ```

### Code Structure

- Keep functions focused and small
- Use dataclasses for simple data structures
- Separate concerns into modules (config.py, link_manager.py, template_engine.py)
- Use Pydantic models for configuration schemas

### Docstrings

- Use Google-style docstrings
- Include Args and Returns sections for functions
- Example:

  ```python
  def get_link_status(self, source: Path, target: Path) -> LinkStatus:
      """Check the status of a symlink.

      Args:
          source: The source file path
          target: The target symlink path

      Returns:
          The current LinkStatus of the target
      """
  ```

### Pydantic Models

- Use for configuration and data validation
- Leverage Field for defaults and descriptions
- Example:
  ```python
  class PackageConfig(BaseModel):
      depends: list[str] = Field(default_factory=list)
      files: list[FileMapping] = Field(default_factory=list)
      variables: dict[str, Any] = Field(default_factory=dict)
  ```

### CLI with Typer

- Use Annotated arguments for help text
- Group related commands with Typer's app
- Provide helpful command descriptions
- Use Rich console for colored output

### Key Files

- `src/dotman/main.py`: CLI entry point
- `src/dotman/cli/__init__.py`: CLI utilities and re-exports all commands from `cli/commands/` subpackage
- `src/dotman/cli/commands/`: CLI commands subpackage containing individual command modules:
  - `__init__.py`: Exports all commands from the subpackage, handles module naming conflicts
  - `absorb.py`: `absorb_changes` command
  - `clone.py`: `clone` command
  - `deploy.py`: `deploy` and `undeploy` commands
  - `history.py`: `history` and `rollback` commands
  - `init.py`: `init` command
  - `pull.py`: `pull` command
  - `push.py`: `push` command
  - `repo.py`: repo subcommands (`add`, `list`, `remove`, `default`, `show`)
  - `skill.py`: `skill install` / `skill show` (ships `src/dotman/skill/SKILL.md`)
  - `status.py`: `status` and `list_packages` commands
  - `watch.py`: `watch` command
- `src/dotman/cli_utils.py`: Typer app definition (`app`, `repo_app`), shared utilities (`console`, `get_config`, `get_repository_option`)
- `src/dotman/core/`: Core modules package:
  - `__init__.py`: Re-exports all core public APIs
  - `config.py`: Configuration loading (Pydantic)
  - `link_manager.py`: Symlink operations
  - `template_engine.py`: Jinja2 rendering
  - `exceptions.py`: Exception hierarchy
- `src/dotman/managers/`: Operational managers package:
  - `__init__.py`: Re-exports all managers public APIs
  - `remote.py`: Remote repository operations
  - `repository.py`: Repository registry management
  - `history.py`: Deployment history tracking
  - `watcher.py`: File system watching
- `src/dotman/services/`: Execution services package:
  - `__init__.py`: Re-exports all services public APIs
  - `hook_executor.py`: Shell command hook execution

### Module Organization

- Keep public API in `__init__.py` minimal
- Use relative imports within the package
- Avoid circular imports by careful ordering

## Landing the Plane (Session Completion)

**When ending a work session**, you MUST complete ALL steps below. Work is NOT complete until `git push` succeeds.

**MANDATORY WORKFLOW:**

1. **File issues for remaining work** - Create issues for anything that needs follow-up
2. **Run quality gates** (if code changed) - Tests, linters, builds
3. **Update issue status** - Close finished work, update in-progress items
4. **PUSH TO REMOTE** - This is MANDATORY:
   ```bash
   git pull --rebase
   bd sync
   git push
   git status  # MUST show "up to date with origin"
   ```
5. **Clean up** - Clear stashes, prune remote branches
6. **Verify** - All changes committed AND pushed
7. **Hand off** - Provide context for next session

**CRITICAL RULES:**
- Work is NOT complete until `git push` succeeds
- NEVER stop before pushing - that leaves work stranded locally
- NEVER say "ready to push when you are" - YOU must push
- If push fails, resolve and retry until it succeeds
