# Research: real Codex workflow needs

Research date: 2026-08-12. Scope: recent openai/codex issues, discussions, comments, related pull requests, current CLI behavior, and competing open-source tools. Issue bodies and comments were read; titles alone were not used for scoring.

Scoring weights: demand 25%, direct Codex relevance 20%, unresolved gap 20%, excellent 2–3 day MVP 15%, install/use simplicity 10%, contribution potential 10%. Each factor is scored from 0–10; totals are out of 100.

## Ten candidates

| # | Candidate | Evidence and distinct-user signal | Official status | Existing third-party options and gap | MVP / platform / install / community | Score |
|---:|---|---|---|---|---|---:|
| 1 | Verifiable task handoff checkpoint | [#29356](https://github.com/openai/codex/issues/29356), [#35935](https://github.com/openai/codex/issues/35935), [#25792](https://github.com/openai/codex/issues/25792), [#24810](https://github.com/openai/codex/issues/24810), plus linked duplicates; at least 12 distinct participants across the cluster | Open. `remote_compaction_v2`, goals, and memories exist, but current reports still reproduce lost task state and repeated work | codex-mem, Handoff, Liminal, Passation, and hook prototypes exist. Most store prose or transcript-derived memory; few bind a checkpoint to current Git state and fail closed on drift | 2–3 days; Windows/macOS/Linux; one Python install; immediately understandable; schema/VCS/hook contributions | **86.0** |
| 2 | One-command isolated CLI worktrees | [#12862](https://github.com/openai/codex/issues/12862), [#23515](https://github.com/openai/codex/issues/23515), [#24846](https://github.com/openai/codex/issues/24846); over 20 distinct users in #12862 comments | Open for CLI; Desktop already has managed worktrees, so official implementation is plausible | codex-yolo, BranchBox, shell helpers, and Claude-oriented tools already work. Many are tmux/Unix-only or much broader, but the category is crowded | 2–3 days; cross-platform possible; Git edge cases and safe cleanup increase maintenance | **82.0** |
| 3 | Local session integrity/recovery doctor | [#21128](https://github.com/openai/codex/issues/21128), [#20340](https://github.com/openai/codex/issues/20340), [#24425](https://github.com/openai/codex/issues/24425), [#28068](https://github.com/openai/codex/issues/28068); more than 20 distinct reporters/commenters | The current `codex doctor --json` in CLI 0.146 checks rollout/state-DB parity and integrity. UI hydration issues remain, but much of the proposed MVP is now official | codex-session-recovery, CodexSessionRepair, codex-desktop-doctor, codex-sessions, and codex-export cover recovery/browsing/export. Formats are private and volatile | 2–3 days, but risky writes and rapid official overlap reduce long-term value | **76.5** |
| 4 | AGENTS.md discovery inspector and linter | [#30788](https://github.com/openai/codex/issues/30788), [#25884](https://github.com/openai/codex/issues/25884), [#7138](https://github.com/openai/codex/issues/7138), [#30789](https://github.com/openai/codex/issues/30789), [#17401](https://github.com/openai/codex/issues/17401); at least 8 distinct requesters/commenters | `codex debug agents-md` is already proposed upstream and reuses internal discovery logic | agentlint, agents-lint, instruction-lint, and commercial GitHub apps already cover stale paths, bloat, and contradictions | Easy cross-platform CLI and CI, but both official and third-party overlap are high | **75.5** |
| 5 | Effective config provenance viewer | [#26255](https://github.com/openai/codex/issues/26255) links six independent config/profile/Desktop issues | Open; app-server already computes origins and layers, so an upstream CLI is the natural fix | No clearly mature standalone tool found. A third party would need to duplicate private precedence logic and could be subtly wrong | 2–3 days for a partial viewer; easy install; brittle long-term | **73.0** |
| 6 | Context/compaction health HUD | [#23794](https://github.com/openai/codex/issues/23794) has 170+ comments, [#22220](https://github.com/openai/codex/issues/22220), [#16812](https://github.com/openai/codex/issues/16812) | Maintainer stated compaction reliability is being improved; indicators have changed across releases | codex-hud, CodexMonitor, context monitors, and usage tools exist. Internal counters are not always stable or exposed | Fast MVP, but high official/competitor overlap and private-log coupling | **72.5** |
| 7 | Event-driven idle-session wake bridge | [#20312](https://github.com/openai/codex/issues/20312), [#16900](https://github.com/openai/codex/issues/16900), [#13733](https://github.com/openai/codex/issues/13733); at least 9 participants in #20312 | Open; app/thread wait primitives are evolving | repowire and custom daemons exist. Correct authentication, dedupe, replay, and authority boundaries make the real MVP larger than it looks | Cross-platform is possible but secure setup is not a 3-minute experience | **69.5** |
| 8 | Project/thread grouping and search | [#17185](https://github.com/openai/codex/issues/17185), [#12564](https://github.com/openai/codex/issues/12564), [#21128](https://github.com/openai/codex/issues/21128); dozens of commenters | Thread rename/pin/archive exist in the app; older-thread visibility remains open | codex-sessions, codex-export, codlogs, agent-sessions and resume finders are mature | Simple, but hard to differentiate and app behavior may fix the main pain | **67.5** |
| 9 | Cross-device/session synchronization | [#12593](https://github.com/openai/codex/issues/12593), [#14722](https://github.com/openai/codex/issues/14722), [#34804](https://github.com/openai/codex/issues/34804); at least 7 distinct users | Remote control and session synchronization are actively changing; one reporter says the narrow CLI/app case now works | codex-workspace-sync exists but needs a self-hosted server | Valuable but not a 2–3 day, local-only, low-risk MVP | **61.5** |
| 10 | Codex local log/storage cleaner | [#28224](https://github.com/openai/codex/issues/28224), [#29532](https://github.com/openai/codex/issues/29532), [#24948](https://github.com/openai/codex/issues/24948); #28224 had 150+ comments | Multiple fixes shipped in 0.142–0.145 and the maintainer closed the main issue as fixed | codex-cleaner and manual SQLite mitigations exist; destructive cleanup is risky | Easy MVP, but the original problem is substantially fixed and writes touch private state | **55.5** |

## Top five factor scores

| Candidate | Demand 25 | Codex 20 | Gap 20 | MVP 15 | Simple 10 | Community 10 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Verifiable handoff | 9.0 | 9.5 | 8.0 | 9.0 | 9.0 | 8.0 | **86.0** |
| CLI worktrees | 9.5 | 9.5 | 6.5 | 8.0 | 8.0 | 8.5 | **82.0** |
| Session doctor | 9.5 | 10.0 | 4.0 | 8.0 | 8.0 | 7.5 | **76.5** |
| AGENTS inspector | 8.0 | 9.5 | 5.5 | 9.0 | 9.0 | 8.0 | **75.5** |
| Config provenance | 7.0 | 9.5 | 7.0 | 7.0 | 8.5 | 6.0 | **73.0** |

## Why TaskSeal won

The first research pass favored a privacy-safe diagnostic bundle and then a session integrity doctor. Testing the current CLI invalidated both ideas: `codex doctor --json` already emits a redacted report and checks local state/rollout parity. They were downgraded rather than built anyway.

The remaining strongest unresolved problem is operational continuity. Current August 2026 reports show compaction can still cause repeated work even with the latest Desktop runtime. TaskSeal deliberately does not attempt to replace first-party compaction or build a general memory system. Its narrow boundary is:

1. record the small set of operational facts a new agent needs;
2. bind those facts to observable Git state;
3. fail visibly if branch, HEAD, dirty state, or changed paths drift;
4. keep checkpoints local unless the user explicitly exports one.

## Why the other top four were not selected

- **CLI worktrees:** strongest raw demand, but Codex Desktop already implements worktrees and several established tools cover the CLI. A new wrapper would compete on polish rather than fill a clean gap.
- **Session doctor:** CLI 0.146 now performs the most important integrity/parity checks. Writing another repair tool against private databases would be fragile and risky.
- **AGENTS inspector:** valuable, but an exact upstream command is already proposed and several linters exist.
- **Config provenance:** the authoritative layer stack already lives inside Codex. Duplicating it externally risks giving users a confidently wrong answer; this should land upstream.

## Workarounds observed

Users currently maintain HANDOFF.md/scratchpads, ask agents to re-read plans, use ExecPlans, create custom pre/post-compaction hooks, export transcripts, or manually compare Git state. These help, but prose artifacts are often stale and are not automatically checked against the workspace. TaskSeal targets that specific missing check.

