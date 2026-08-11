# Roadmap

The roadmap is intentionally small and evidence-driven.

## Now

- Validate the checkpoint against branch, HEAD, dirty state, and changed paths.
- Keep local history and export a human-reviewable handoff.
- Verify Windows, Linux, and macOS through tests and CI.

## Next

- Add an optional Codex hook/skill integration for pre-compaction checkpoint prompts, based on openai/codex#29356 and #35935.
- Add a machine-readable continuation-envelope export after the community converges on a stable schema.
- Add a repeated-work warning using command fingerprints without storing command output.

## Later

- Support additional version-control backends only after concrete user reports.
- Explore signed checkpoints for team handoffs if real tamper-evidence requirements emerge.

