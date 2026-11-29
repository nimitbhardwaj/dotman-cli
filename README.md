<p align="center">
  <img src="https://cdn.jsdelivr.net/gh/nimitbhardwaj/dotman-cli@master/assets/banner.svg" alt="dotman: dotfiles that link, render, and roll back" width="100%">
</p>

<p align="center">
  <a href="https://pypi.org/project/dotman-cli/"><img src="https://img.shields.io/pypi/v/dotman-cli?color=6366f1&label=pypi" alt="PyPI"></a>
  <a href="https://pypi.org/project/dotman-cli/"><img src="https://img.shields.io/pypi/pyversions/dotman-cli?color=8b5cf6" alt="Python"></a>
  <a href="https://github.com/nimitbhardwaj/dotman-cli/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/nimitbhardwaj/dotman-cli/ci.yml?branch=master&label=tests" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-22d3ee" alt="MIT"></a>
</p>

<p align="center">
  <b>One repo. Every machine. No surprises.</b><br>
  dotman symlinks your dotfiles into place, renders the ones that differ per machine,<br>
  and shows you exactly what drifted before you touch anything.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#60-second-start">Quick start</a> ·
  <a href="#why-dotman">Why dotman</a> ·
  <a href="#built-for-ai-agents">AI agents</a> ·
  <a href="docs/guide.md">Full guide</a>
</p>

<p align="center">
  <img src="https://cdn.jsdelivr.net/gh/nimitbhardwaj/dotman-cli@master/assets/demo.svg" alt="dotman deploy, status and diff in a terminal" width="760">
</p>

## Install

```bash
pipx install dotman-cli        # or: uv tool install dotman-cli
```

Python 3.12+. macOS and Linux.

## 60-second start

```bash
cd ~/dotfiles && dotman init     # creates .dotman/config.yaml + local.yaml
```

Describe your files once in `.dotman/config.yaml`:

```yaml
variables:
  email: you@example.com

packages:
  zsh:
    files:
      - { source: zsh/zshrc, target: ~/.zshrc }
  git:
    files:
      - { source: git/gitconfig.j2, target: ~/.gitconfig }   # .j2 = rendered template
  nvim:
    depends: [git]
    files:
      - { source: nvim, target: ~/.config/nvim }             # a whole directory
```

Pick what this machine gets in `.dotman/local.yaml`, then ship it:

```yaml
packages: [zsh, git, nvim]
```

```bash
dotman deploy -n    # preview
dotman deploy       # link + render
dotman status       # Linked / Synced / Modified / Conflict
```

Already have a `~/.zshrc`? `dotman absorb zsh` moves it into the repo and links it back.

## Why dotman

|   |   |
| --- | --- |
| 🔗 **Symlinks, not copies** | Edit `~/.zshrc`, and you've edited the repo. Directories are linked file by file, so app-generated junk stays out. |
| 🧩 **Templates when you need them** | Any `*.j2` file is rendered with Jinja2. Typo'd variables fail the deploy instead of shipping an empty string. |
| 💻 **Per-machine without branches** | `local.yaml` picks packages, overrides variables and retargets files. Same repo on your laptop and your servers. |
| 🔍 **See drift before it bites** | `dotman status` and `dotman diff` show which rendered files were hand-edited, as a real unified diff. |
| ⏪ **Undo is a command** | Every deploy is logged. `dotman rollback` restores the previous state, and `--force` always backs up first. |
| 🪝 **Hooks and doctor** | Pre/post-deploy shell hooks, plus `dotman doctor` to check that `nvim`, `tmux` & co. are actually installed. |
| 🌍 **Git built in** | `dotman clone user/repo --init`, `dotman pull`, `dotman push`. Manage several repos with `dotman repo`. |
| 🤖 **Agent-ready** | `dotman skill install` teaches Claude Code, Codex & friends to manage your dotfiles safely, dry-run first. |

## Built for AI agents

Ask Claude to *"add my tmux config to my dotfiles"* and let it do the work. dotman ships its own agent skill, so Claude Code, Codex and other agents know the config format, the commands and the safe way to use them.

```bash
dotman skill install                      # Claude Code: ~/.claude/skills/dotman/SKILL.md
dotman skill install -d ~/.agents/skills  # Codex and other agents that read a skills dir
dotman skill show                         # print it for any other agent
```

With the skill installed, your agent:

- **Previews before it acts.** It runs `-n` / `--dry-run` and shows you the plan before any deploy, undeploy, absorb, rollback or clean, and asks before it pushes.
- **Edits the source, not the symlink.** It changes files in your repo, never a rendered file in `$HOME` that the next deploy would overwrite.
- **Finds the right repo first.** It checks `dotman repo show` and passes `-c` / `-r` instead of guessing.
- **Knows the recipes.** Adopting an existing file, editing a template, and debugging with `status` → `diff` → `doctor`.

dotman is also easy for an agent to drive on its own:

| | |
| --- | --- |
| 📄 **Declarative** | Everything lives in two small YAML files an agent can read and edit. |
| 🧪 **Dry-run everywhere** | Every command that touches your home directory can preview first. |
| 🚦 **Exit codes, not vibes** | `diff` exits 1 on drift and failed deploys exit 1, so checks are scriptable. |
| 🧯 **Loud failures** | An undefined template variable fails the deploy and names the variable. |
| ⏪ **Safe to experiment** | `--force` backs up first, and `dotman rollback` undoes a whole deploy. |

## Commands

| Command | What it does |
| --- | --- |
| `dotman deploy [pkg…]` | Link and render (`-n` preview, `-f` replace with backup) |
| `dotman undeploy [pkg…]` | Remove links and unedited rendered files |
| `dotman status` / `dotman diff` | Per-file state / content drift (exit 1 on drift) |
| `dotman absorb [pkg…]` | Pull existing files into the repo and link them back |
| `dotman history` / `dotman rollback` | Deploy log and undo |
| `dotman watch` | Redeploy on change |
| `dotman doctor` | Check required executables |
| `dotman clean` | Remove orphaned symlinks |
| `dotman clone` / `pull` / `push` | Git sync |
| `dotman repo add\|list\|default\|show\|remove` | Multiple dotfiles repos |
| `dotman skill install` | Install the AI agent skill |

Every option, config key and edge case is in the **[full guide](docs/guide.md)**.

## Contributing

```bash
uv sync --dev && uv run pytest
```

Issues and PRs welcome. Run `uv run ruff check . && uv run mypy .` before opening one.

## License

MIT
