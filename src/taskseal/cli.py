from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import logging
from pathlib import Path
import sys

from . import __version__
from .checkpoint import (
    create_checkpoint, export_markdown, initialize, load_checkpoint, render_markdown,
    save_checkpoint, verify_checkpoint,
)
from .config import load_config
from .errors import TaskSealError
from .git import find_root, read_state

LOG = logging.getLogger("taskseal")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="taskseal", description="Verifiable checkpoints for coding-agent handoffs")
    parser.add_argument("--version", action="version", version=f"TaskSeal {__version__}")
    parser.add_argument("--verbose", action="store_true", help="show diagnostic logging on stderr")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="initialize TaskSeal in the current Git repository")
    init.add_argument("--force", action="store_true", help="replace the existing TaskSeal config")

    save = sub.add_parser("save", help="save a checkpoint bound to the current Git state")
    save.add_argument("--goal", required=True, help="current objective")
    save.add_argument("--next", required=True, dest="next_action", help="single next action")
    save.add_argument("--status", default="active", choices=["active", "blocked", "ready-for-review"])
    save.add_argument("--decision", action="append", default=[], help="decision that must survive the handoff")
    save.add_argument("--blocker", action="append", default=[], help="unresolved blocker")
    save.add_argument("--evidence", action="append", default=[], help="test/result or other evidence")
    save.add_argument("--json", action="store_true", help="emit machine-readable output")

    show = sub.add_parser("show", help="show the current checkpoint")
    show.add_argument("--json", action="store_true", help="emit the raw checkpoint JSON")

    verify = sub.add_parser("verify", help="compare the checkpoint with the current Git state")
    verify.add_argument("--json", action="store_true", help="emit machine-readable output")

    export = sub.add_parser("export", help="export a reviewable Markdown handoff")
    export.add_argument("--output", type=Path, default=Path("TASKSEAL_HANDOFF.md"))
    export.add_argument("--force", action="store_true", help="replace an existing export")
    return parser


def _root() -> Path:
    return find_root(Path.cwd())


def run(args: argparse.Namespace) -> int:
    root = _root()
    if args.command == "init":
        config_path, ignore_path = initialize(root, args.force)
        print(f"Initialized TaskSeal: {config_path.relative_to(root)}")
        print(f"Local checkpoints are ignored by Git: {ignore_path.relative_to(root)}")
        return 0

    config = load_config(root)
    if args.command == "save":
        state = read_state(root, config.include_paths)
        checkpoint = create_checkpoint(
            state, config, goal=args.goal, next_action=args.next_action, status=args.status,
            decisions=args.decision, blockers=args.blocker, evidence=args.evidence,
        )
        path = save_checkpoint(root, config, checkpoint)
        if args.json:
            print(json.dumps({"checkpoint": asdict(checkpoint), "path": str(path.relative_to(root))}, ensure_ascii=False))
        else:
            print(f"Saved checkpoint {checkpoint.id}")
            print(f"Next: {checkpoint.next_action}")
            print("A new session should run `taskseal verify` before continuing.")
        return 0


    checkpoint = load_checkpoint(root, config)
    if args.command == "show":
        if args.json:
            print(json.dumps(asdict(checkpoint), ensure_ascii=False, indent=2))
        else:
            print(render_markdown(checkpoint))
        return 0

    state = read_state(root, config.include_paths)
    verification = verify_checkpoint(checkpoint, state)
    if args.command == "verify":
        if args.json:
            print(json.dumps(asdict(verification), ensure_ascii=False))
        elif verification.valid:
            print("VALID: checkpoint matches the current Git state.")
            print(f"Next: {checkpoint.next_action}")
        else:
            print("DRIFT: checkpoint does not match the current Git state.")
            for item in verification.differences:
                print(f"- {item}")
            print("Review the differences or create a fresh checkpoint before continuing.")
        return 0 if verification.valid else 3
    if args.command == "export":
        output = args.output if args.output.is_absolute() else root / args.output
        if output.exists() and not args.force:
            raise TaskSealError(f"{output.name} already exists (use --force to replace it)")
        export_markdown(output, render_markdown(checkpoint, verification))
        print(f"Exported {output.relative_to(root) if output.is_relative_to(root) else output}")
        return 0
    raise TaskSealError(f"unknown command: {args.command}")


def main(argv: list[str] | None = None) -> int:
    # Windows still commonly reports a legacy locale encoding for redirected
    # streams. JSON and Markdown output are part of TaskSeal's public contract,
    # so make pipes/files deterministic without changing an interactive TTY.
    if sys.platform == "win32":
        if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if not sys.stderr.isatty() and hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.WARNING, format="%(levelname)s %(message)s")
    try:
        return run(args)
    except TaskSealError as exc:
        LOG.debug("TaskSeal command failed", exc_info=True)
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
