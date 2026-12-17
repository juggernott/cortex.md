# Contributing to Cortex.md

Use Python 3.11 or later and run `python -m unittest -v` before opening a pull request. Tests run offline. Use fictional data only.

For a client compatibility report, give the tool and version, whether it read from the default branch, whether it can supply a file SHA on writes, and whether a stale edit was rejected. Include reproduction steps. Never post credentials, private file contents or a private repository URL.

Changes to write behavior should include a test of two clients modifying the same topic. Keep the public documentation and prompt in sync. The static demo lives under `docs/` and never needs a token.
