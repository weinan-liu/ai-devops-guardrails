# ai-devops-guardrails

Practical, vendor-neutral guardrail patterns and deterministic pre-flight checks for running AI coding agents (Claude Code, Codex, local CLI agents) safely alongside DevOps, SRE, and Test Infrastructure workflows.

![Multi-Agent Concurrency Guardrails Architecture](architecture.png)

## Why This Repo Exists

When multiple AI agents operate on the same repository or operational notes in parallel, they quickly hit classic distributed-systems failure modes:

- **Lost updates / write conflicts:** Concurrent edits to a single shared source-of-truth file overwrite each other.
- **Sequential ID races:** Parallel runs pick the same next ID (e.g., `ITEM-101`) and collide.
- **Silent drift or accidental secret leaks:** Unchecked agent outputs land directly in tracked files.

The fix is not longer prompts — it is standard infrastructure engineering: **isolation, single-writer ownership, deterministic pre-flight gates, and human approval**.

## What Is Included

1. **`single-writer-inbox.md`** — Specification for the Single-Writer + Append-Only Inbox pattern and sequential ID ownership.
2. **`check_inbox.py`** — Zero-dependency Python 3 deterministic pre-flight validator for local hooks and CI pipelines:
   - Enforces strict timestamped filenames (`YYYY-MM-DD_HHMM_<agent>_<topic>.md`)
   - Verifies required metadata fields (`Date`, `Agent`, `Scope`, `Summary`)
   - Scans for accidental secrets (AWS keys, GitHub tokens, private key headers, Bearer tokens, raw passwords)
   - Exits `0` only when every inbox entry passes
3. **`2026-12-25_0900_codex_ci-scan-summary.md` & `2026-12-25_0915_claude_k8s-lab-notes.md`** — Clean sample inbox entries ready to validate.
4. **`architecture.png`** — High-level architecture diagram of the workflow.

## Quick Start

```bash
# Run the deterministic guardrail check against the sample inbox entries
python3 check_inbox.py .
```

Expected output:

```text
[PASS] 2026-12-25_0900_codex_ci-scan-summary.md
[PASS] 2026-12-25_0915_claude_k8s-lab-notes.md

All 2 inbox file(s) passed guardrail checks.
```

## License

MIT
