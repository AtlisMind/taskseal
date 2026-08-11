# TaskSeal

**Verifiable, local-first checkpoints for coding-agent handoffs.**

Long Codex tasks can lose operational state after compaction or a session switch. A prose handoff may also become stale after the branch, commit, or working tree changes. TaskSeal binds the handoff to observable Git state, so the next session knows whether it is still safe to continue.

An open-source project by AtlisMind.

## Problem

Coding-agent handoffs often say what to do next, but cannot prove that the repository is still in the state the author saw. This leads to repeated investigation, reopened decisions, missed blockers, or work performed on the wrong branch.

TaskSeal stores only the operational facts you provide plus a Git snapshot. It does **not** read chat history, prompts, source contents, tokens, cookies, or API keys.

## Demo

```console
$ taskseal save --goal "Finish parser error handling" \
    --next "Add the interrupted-write integration test" \
    --decision "Keep the runtime dependency-free" \
    --evidence "python -m unittest: 9 passed"
Saved checkpoint 20260812T091500Z-a1b2c3d4
Next: Add the interrupted-write integration test
A new session should run `taskseal verify` before continuing.

$ taskseal verify
VALID: checkpoint matches the current Git state.
Next: Add the interrupted-write integration test
```

If another process commits or changes the working tree:

```console
$ taskseal verify
DRIFT: checkpoint does not match the current Git state.
- HEAD changed: 7c0c3d08e8bc -> f21417bb61a0
Review the differences or create a fresh checkpoint before continuing.
```

## Install

Install the tagged release directly from GitHub:

```bash
pipx install "git+https://github.com/atlismind/taskseal.git@v0.1.0"
```

For development:

```bash
python -m pip install -e .
```

Python 3.11+ and Git are required. There are no runtime package dependencies.

## Usage

Initialize once in a Git repository:

```bash
taskseal init
```

Create a checkpoint before compaction, interruption, or a session handoff:

```bash
taskseal save \
  --goal "Ship retry handling" \
  --next "Run the Windows integration test" \
  --status active \
  --decision "Retry only idempotent requests" \
  --blocker "macOS CI result is pending" \
  --evidence "unit tests passed: 42"
```

At the start of the next session:

```bash
taskseal verify
taskseal show
```

Export a reviewable, optionally committable handoff:

```bash
taskseal export --output TASKSEAL_HANDOFF.md
```

Machine-readable output is available on `save`, `show`, and `verify` with `--json`.

## What gets stored

Local checkpoints contain:

- goal, next action, decisions, blockers, and evidence supplied on the command line;
- repository directory name, branch, commit SHA, dirty flag, and relative changed paths;
- timestamp, schema version, and checkpoint ID.

Checkpoint history lives under `.taskseal/` and is ignored by Git by default. `.taskseal.toml` is safe to commit. `taskseal export` is the explicit path for sharing a handoff.

## Configuration

`taskseal init` creates `.taskseal.toml`:

```toml
checkpoint_dir = ".taskseal/checkpoints"
include_paths = true
max_items = 20
```

Set `include_paths = false` if relative changed-file names are sensitive. TaskSeal rejects checkpoint directories that escape the repository.

## Exit codes

| Code | Meaning |
|---:|---|
| 0 | Success, or checkpoint is valid |
| 2 | Invalid arguments, configuration, repository, or checkpoint |
| 3 | Checkpoint is readable but Git drift was detected |

## Uninstall

```bash
pipx uninstall taskseal
```

Uninstalling does not delete project checkpoints. Remove `.taskseal/` and `.taskseal.toml` yourself only after deciding the saved handoffs are no longer needed.

## Development

```bash
python -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [the research](docs/RESEARCH.md), and [the roadmap](docs/ROADMAP.md).

TaskSeal is an independent community project. It is not affiliated with or endorsed by OpenAI.
