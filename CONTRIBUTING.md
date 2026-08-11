# Contributing

Thank you for improving TaskSeal. Keep changes small, testable, privacy-preserving, and cross-platform.

## Setup

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Pull requests

1. Open an issue for behavior or schema changes.
2. Add tests for Windows-safe paths, spaces, and Unicode when filesystem behavior changes.
3. Do not add telemetry, network calls, prompt collection, or source-content collection to the default path.
4. Update both READMEs for user-facing behavior.
5. Add an entry to `CHANGELOG.md` under Unreleased.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

