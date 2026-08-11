# Privacy

TaskSeal is local-only and makes no network requests.

## Data read

TaskSeal reads Git metadata needed for verification: repository root, branch, HEAD, dirty status, and optionally relative changed paths. It reads `.taskseal.toml` and its own checkpoint JSON.

## Data not read

TaskSeal does not read chat transcripts, Codex session databases, prompts, source file contents, environment variables, authentication files, API keys, tokens, cookies, or browser data.

## Data written

Local checkpoint JSON is written atomically under `.taskseal/`, which is ignored by Git by default. An exported Markdown handoff is written only when the user runs `taskseal export`.

Goals, decisions, blockers, evidence, filenames, branch names, and commit IDs may still be sensitive. Review exports before committing or sharing them. Set `include_paths = false` to omit changed paths.

TaskSeal has no telemetry.

