---
name: dotman
description: Manage dotfiles with the dotman CLI (symlinks + Jinja2 templates, YAML packages). Use when the user wants to add a config file to their dotfiles, deploy/undeploy dotfiles, check dotfile status or drift, edit .dotman/config.yaml or local.yaml, absorb new files, roll back a deployment, or sync a dotfiles repo with git.
---

# dotman

dotman links files from a dotfiles repo into `$HOME`. Plain files become
symlinks; `*.j2` files are rendered with Jinja2 and written as real files.

## Find the repo first

Resolution order: `--repo NAME` > `--config-dir DIR` > `$DOTMAN_CONFIG_DIR` >
current dir (if it has `.dotman/config.yaml`) > default registered repo.

```bash
echo "$DOTMAN_CONFIG_DIR"; dotman repo show   # which repo am I acting on?
```

Every command accepts `-c DIR` and `-r NAME`. Pass one explicitly when unsure.

## Layout

```
<repo>/
  .dotman/config.yaml   # shared: packages, variables, settings, includes
  .dotman/local.yaml    # per machine: which packages are enabled, var overrides
  .dotman/history.yaml  # deployment log (written by deploy)
  .dotman/backups/      # files moved aside by --force
  <package dirs>/       # the actual dotfiles
```

## config.yaml

```yaml
includes: ["os/macos.yaml"]          # optional; relative to this file
variables:
  email: "me@example.com"
packages:
  git:
    files:
      - source: git/gitconfig.j2     # template -> rendered real file
        target: ~/.gitconfig
  nvim:
    depends: [git]                   # deps must ALSO be enabled in local.yaml
    files:
      - source: nvim                 # directory -> one symlink per file inside
        target: ~/.config/nvim
        absorb_ignore: ["lazy-lock.json", "node_modules"]
    variables: {theme: dracula}
    hooks:
      pre_deploy: ["mkdir -p ~/.cache/nvim"]       # failure skips the package
      post_deploy: ["echo {{ package_name }} {{ target_dir }}"]  # failure warns
    doctor:
      executables:
        - {name: nvim, severity: error}
```

## local.yaml

```yaml
packages: [git, nvim]          # only these deploy by default
variables: {theme: onedark}    # overrides config.yaml variables
file_overrides:                # per-machine change to a mapping
  gitconfig.j2:                # key: mapping source, or its file name
    target: ~/.gitconfig-work
```

Variable precedence (last wins): global `variables` < local `variables` <
package `variables`.

## Commands

| Goal | Command |
| --- | --- |
| Preview a deploy | `dotman deploy -n [pkg...]` |
| Deploy | `dotman deploy [pkg...]` |
| Replace existing real files (backs them up) | `dotman deploy -f [pkg...]` |
| Remove symlinks + unedited rendered files | `dotman undeploy [pkg...]` |
| Per-file state | `dotman status [pkg...]` |
| Content drift (exit 1 if any) | `dotman diff [pkg...]` |
| Packages + enabled + deps | `dotman list` |
| Missing executables | `dotman doctor [pkg...]` |
| Move new files from a target dir into the repo | `dotman absorb --dry-run [pkg...]` then without `--dry-run` |
| Orphaned symlinks / empty dirs | `dotman clean -n [pkg...]` |
| Deploy log / undo | `dotman history`, `dotman rollback -n [ID]` |
| Git sync | `dotman pull`, `dotman push` (stages + commits + pushes) |
| Repos | `dotman repo list|show|add NAME PATH|default NAME|remove NAME` |
| New repo | `dotman init`, `dotman clone user/repo --init` |

`status` values: Linked, Synced (template matches), Modified (template output
differs), Not deployed, Conflict (real file in the way), Broken link, Missing
source.

## Workflows

**Add an existing file or directory (e.g. `~/.zshrc`) to dotfiles**

```bash
# 1. config.yaml: package `zsh` with source zsh/zshrc, target ~/.zshrc
# 2. local.yaml: add `zsh` to packages
dotman absorb --dry-run zsh   # shows what moves into the repo
dotman absorb zsh             # moves the file into the repo, symlinks it back
dotman status zsh             # expect Linked
```

`absorb` never overwrites an existing repo file and skips `.j2` sources.

**Change a templated file**: edit the `.j2` source in the repo, never the
rendered target. Then `dotman diff pkg` and `dotman deploy pkg`.

**Something looks wrong**: `dotman status`, then `dotman diff`, then
`dotman doctor`.

## Rules for agents

1. Run with `-n` / `--dry-run` first and show the user the plan before any
   `deploy -f`, `undeploy`, `rollback`, `clean`, `absorb`, or `push`.
2. Edit files in the repo, not the symlink targets in `$HOME`. Editing a
   symlinked target edits the repo anyway; editing a rendered template target
   is lost on next deploy.
3. A package passed on the command line must be defined in config.yaml, and
   all its `depends` must be listed in local.yaml, or the command fails.
4. `clean` without `-n` asks for confirmation on stdin; `repo remove` needs
   `-f` to skip its prompt.
5. Output is Rich tables meant for humans; there is no `--json`. Use exit codes
   (`diff` exits 1 on drift, failed deploys exit 1) for scripting.

## Templates

Undefined variables are an error (deploy fails, names the variable). For
optional values use `{{ x | default('') }}` or `{% if x is defined %}`.
Hooks are rendered the same way and also get `package_name`, `dotfiles_dir`,
and `target_dir` (parent of the package's first target).
