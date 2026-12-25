# Pattern: Single-Writer + Append-Only Inbox

## Problem

When 2 to 5 AI coding agents run concurrently against shared markdown state or tracking registries:
- Concurrent read-modify-write loops silently overwrite peer edits.
- Parallel tasks computing `max_id + 1` collide on the same sequential ID.

## Solution

1. **Read-Only Source of Truth:** Every agent reads the authoritative state file before starting work, but never writes to it directly.
2. **Append-Only Inbox:** External agents write only brand-new, timestamped files (`YYYY-MM-DD_HHMM_<agent>_<topic>.md`) into `inbox/`. Because filenames are unique per event, concurrent runs never collide.
3. **Deterministic Pre-Flight Gate:** Run `scripts/check_inbox.py` locally and in CI to verify structure and block accidental secrets before review.
4. **Single-Writer Reconciliation + Archive:** One designated merger reviews and reconciles inbox entries into the source of truth, appends a one-line changelog entry, and moves processed files to `inbox/archived/`.
5. **Sequential ID Ownership:** Only one designated writer allocates sequential record IDs; parallel workers write isolated report files first.
